# Build OLGA Iris

**This is the guide for the first prototype.** All forces and times are calculated or estimated, so test every step, and [tell us](https://github.com/hronkrobotics/Cobot_Gripper/issues) where a step does not fit.

![OLGA Iris, the three-finger gripper: a dark printed body with three curved arms and three orange fingers, half open](../../docs/img/iris_hero.jpg)

**13 steps, about 11 hours of work without the board, plus 2 days for glue.** Same steps in 3D: https://olga.hronk.ca/build

> [!WARNING]
> Three springs close this hand, also without power. They go in at step 8. From then on: glasses on, never open the fingers with your hands, and the board stays plugged into the motor whenever a finger moves. This is not a safety device. Read [SAFETY.md](../../SAFETY.md) first.

**Print the test coupon first.** It is a small print with pieces of the real parts. [Try every piece](../print_coupon/README.md), then print the hand. Some round fits still need a little sandpaper after that, the steps say where.

![Test coupon of OLGA Iris: eleven small pieces of the real parts with numbers, five rings for the small bearing and a piece of a soft finger](../print_coupon/coupon_iris.jpg)

**Have ready**

- [ ] [Bought parts](../../bom/OLGA_IRIS.md)
- [ ] [Printed parts](../PRINT.md#olga-iris), Body and Crown one after the other on the same printer
- [ ] [Metal parts](../ORDER_METAL.md#olga-iris)
- [ ] [Board](../../electrical/README.md), soldered and tested alone, with [firmware](../../software/firmware_ak/README.md) 2.11 or newer. Older firmware does not know OLGA Iris
- [ ] [Motor, turned by hand with a meter on its plug, plus contact marked](../../dev/tests/protocols/1_before_power.md#t02-motor-alone). At 0 V stop: the brake cannot work
- [ ] [Tools](../../bom/TOOLS.md), and [six sizes measured](BUILD.md#measure-these-things-first)
- [ ] From the house: strong string, tape, a rubber band, a towel, a pencil, dry cardboard, kitchen foil, a block of soft foam, a phone that films 240 pictures in a second, and a second person for step 8

**The plan:** you build the hand once without springs, and the motor moves it slowly (step 7). When it runs freely, you take it apart again and the springs go in (step 8). Do the gluing of steps 1 and 2 on the same day, then one day of waiting is enough. The leads of step 3 fit into that day.

**Front** has the words OLGA and IRIS on it, **rear** has the cable. The **window** is the hole for the USB plug. **Right** is always the side of the window. In pictures from the front it is on the left.

## Measure these things first

Ten minutes with a caliper. The makers do not publish these sizes, or they differ. Measure them before you print the body and order the metal parts.

| Measure | Good | If not |
|---|---|---|
| Angle between the two legs of a free spring, and its outside | 72 degrees, 15 more or less, and 24.6 mm outside | Ask for help: the slots for its legs must change |
| Width of the steel cores over two flat sides | 9.8 to 10.0 mm | Over 10.05 mm: sand the sockets of sectors and arms |
| Depth of the threaded holes in the front ring of the motor, with a thin rod | 4.9 mm or more | Grind the tips of the screws. Under 4.5 mm: ask for help before you order the motor plate |
| Turns of an M2.5 screw in these holes, by hand | 3.5 or more | The same. Only the last 1.6 mm have a thread |
| Round recess in the turning disc of the motor | 15 mm | Tell the shop the real size for the round boss of the hub |
| Depth of the M6 threads in the flange of your robot | 7.0 mm or more | Grind the four screws. An older UR5 (CB3) has only 6 mm: 9.0 mm long for it |

<!-- source: motor and robot: dev/tests/protocols/1_before_power.md, T01 A2 to A4. Recess 15 mm: drawings/hub.pdf, the boss is 14.94 +/-0.02. Hexagon: the printed socket is 10.1. Spring: 15 degrees is the limit that mechanical/tolerances/iris_drive.py assumes -->

## Step 1: Everything that melts or needs glue

**95 min, then 24 h for the glue**

> [!WARNING]
> The iron and a fresh insert burn your skin. Epoxy can cause an allergy that stays: wear gloves for it.

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [Body](print/stl/Body.stl) | 1 | printed |
| 2 | [Crown](print/stl/Crown.stl) | 1 | printed |
| 3 | [Arm](print/stl/Arm.stl) | 3 | printed |
| 4 | [Foot Strip](drawings/foot_strip.pdf) | 4 | metal |
| 5 | [Steel core, M6 x 60](https://www.digikey.ca/en/products/detail/w%C3%BCrth-elektronik/970600611/6174895) | 3 | bought |
| 6 | [Ball bearing 6805, 25 x 37 x 7](https://www.mcmaster.com/5972K158/) | 3 | bought |
| 7 | [M6 x 12 countersunk screw](https://www.mcmaster.com/91294A236/) | 3 | bought |
| 8 | [M4 heat-set insert, 8.2 mm long](https://www.mcmaster.com/94459A170/) | 3 | bought |
| 9 | [M3 heat-set insert](https://www.mcmaster.com/94459A130/) | 4 | bought |
| | Motor Plate, to try | 1 | step 2 |
| | M3 x 6 socket head screw, to try | 4 | step 7 |
| | M4 x 35 countersunk screw, to try | 3 | step 5 |
| | Robot Plate | 1 | step 12 |
| | M4 x 10 countersunk screw | 4 | step 13 |
| | [Epoxy, slow, two parts](https://www.mcmaster.com/1813A221/) | a little | bought |

**Tools:** torque screwdriver · soldering iron, 240 °C, with insert tips for M3 and M4 · blade · drill 3.2 mm, turned by hand · sandpaper 240 · 2.5 mm hex key · 4 mm hex key · grease · alcohol · towel · nitrile gloves · dust mask · sandpaper 120

**How tight:** M6: 0.5 N m.

### 1a. Seven inserts

![Step 1: The seven inserts go in from above: three M4 near the edge, four M3 round the middle](guide/step_01.jpg)

*The seven inserts go in from above: three M4 near the edge, four M3 round the middle.*

1. Practice on the [test coupon](../print_coupon/README.md) first: number 8 is for an M4 insert, number 9 for an M3.
2. Stand the body on its foot.
3. Melt an M4 insert into each of the three screw holes near the edge. It ends below the cone at the top of the hole.
4. Melt an M3 insert into each of the four 4 mm holes round the middle, also from above. Stop 0.2 mm below the face. The lower ends are then flush with the underside, where the motor plate will lie.
5. Cut off melted plastic on both sides with a blade, away from your fingers.
6. The three 3 mm holes stay empty. Turn a 3.2 mm drill through them by hand, in step 8 pins go in there.

### 1b. Foot strips

![Step 1: A strip goes flush into the foot round each side screw, two on the right and two on the left](guide/step_01b.jpg)

*A strip goes flush into the foot round each side screw, two on the right and two on the left.*

1. Roughen the strips and their pockets with sandpaper 120, with a dust mask on, and wipe both with alcohol.
2. Glue them into the outside of the foot with a thin film of epoxy, countersinks outside.
3. Grease the edges of the robot plate and the four M4 x 10 a little.
4. Stand the foot on the robot plate and put the four M4 x 10 in lightly. Wipe the rest of the glue off.

### 1c. Big bearings

![Step 1: The crown from below: a big bearing goes into each round seat](guide/step_01c.jpg)

*The crown from below: a big bearing goes into each round seat.*

1. Lay the crown upside down on a towel.
2. Try each 6805 bearing dry in its round seat. It goes in by hand. Too tight: sand the seat.
3. Rub a thin film of epoxy on the outer ring. Nothing may reach the seal.
4. Press each bearing in, only on its outer ring, until it lies on the lip all round.

### 1d. Steel cores of the fingers

![Step 1: One arm from below: the steel core is glued into its socket, the M6 x 12 comes from below](guide/step_01d.jpg)

*One arm from below: the steel core is glued into its socket, the M6 x 12 comes from below.*

1. Push an M6 screw through the thin layer in the floor of the socket of each arm. The printer closed the hole there.
2. Clean three steel cores with alcohol and rub a thin film of epoxy on the lower 14 mm of each, as deep as the socket. No glue in the thread.
3. Push a core into the socket of each arm until it stands on the floor, and fix it from below with an M6 x 12. Wipe off all glue that comes out: later the soft sleeve must lie on the arm.
4. Wait 24 hours, then take the robot plate off. No springs before 72 hours.

**Good when:** The bare motor plate lies flat against its place from below, and four M3 x 6 turn into it by hand. An M4 x 35 turns into each of the three deep inserts by hand. All three big bearings turn freely, no edge of a strip can be felt, and no steel core moves in its arm.

## Step 2: Motor unit

**45 min, with one wait of 24 h for the glue**

> [!WARNING]
> Never take longer screws than M2.5 x 8 for the motor: the holes are 5 mm deep, only the last 1.6 mm have a thread. A screw that stands on the bottom feels tight and holds nothing.

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [Motor AK45-10](https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html) | 1 | bought |
| 2 | [Gear, 18 teeth](https://jlcmc.com/product/s/C02/CCLE/standard-spur-gear-pressure-angle-20-module-1.5) | 1 | bought |
| 3 | [Motor Plate](drawings/motor_plate.pdf) | 1 | metal |
| 4 | [Hub, 18.1 mm long](drawings/hub.pdf) | 1 | metal |
| 5 | [M2.5 x 8 countersunk screw](https://www.mcmaster.com/91294A035/) | 6 | bought |
| | [Loctite 638](https://www.mcmaster.com/91458A433/) | a little | bought |

**Tools:** torque screwdriver · three 1.5 mm hex keys, straight · caliper · Loctite 243 · setup adapter of the motor (RUBIK LINK) · a PC · 24 V bench supply with a current limit · safety glasses · nitrile gloves · alcohol · feeler gauge · screwdriver

**How tight:** M2.5 in the motor ring: 0.25 N m, not more. M2.5 in the disc: 0.45 N m.

### 2a. Gear on the hub

![Step 2: The gear goes onto the hub, with the three screws already inside](guide/step_02.jpg)

*The gear goes onto the hub, with the three screws already inside.*

1. Try the lower boss of the hub in the round recess of the motor disc. It drops in with 0.04 to 0.08 mm of play.
2. Put the three M2.5 x 8 into the hub, heads toward the gear. They go into the turning disc: 5.9 mm may stand out at most, grind a longer one now, with glasses on. They stay there.
3. Try the gear dry on the stem. It must slide on.
4. Glue it on with Loctite 638, no glue on the screws. A tooth gap stands over each screw: keep a 1.5 mm key through each gap in its screw until the glue holds.
5. Wait 24 hours, no activator. Later it opens only with heat.

### 2b. Motor settings

![Step 2: What is connected to what while the motor gets its settings](guide/step_02d.jpg)

*What is connected to what while the motor gets its settings.*

1. Connect the motor to a PC with its [setup adapter](../../software/firmware_ak/README.md#a-motor-settings).
2. Set the Motor ERPM limit to Min -8400 and Max 8400. The tool counts electrical turns: 8400 is 60 rpm at the turning disc, 60 would be 0.43 rpm.
3. Set the phase current to 1.4 A, the bus current to 1.5 A, CAN to 1 Mbps, the feedback to 500 Hz and the timeout to 100 ms.
4. Switch the 24 V off and on, and read all values back. Then switch off, wait 10 seconds and unplug the motor.
5. These values are only for OLGA Iris. A motor that moves to another hand needs the values of that hand.

### 2c. Plate and hub on the motor

![Step 2: First the plate with its three screws, then the hub with its gear and the three screws inside](guide/step_02b.jpg)

*First the plate with its three screws, then the hub with its gear and the three screws inside.*

![Step 2: Seen from below: the half round notch of the plate is on the side of the motor plug](guide/step_02c.jpg)

*Seen from below: the half round notch of the plate is on the side of the motor plug. Later nobody can turn the plate.*

1. Push each M2.5 x 8 through the motor plate. What stands out must be 0.1 mm less than the depth of its hole in the motor, else grind the tip.
2. Turn the plate until the half round notch in its edge stands on the side of the motor plug. Screw it on, countersinks up, a small drop of Loctite 243 on each screw.
3. New motor: do [test T02](../../dev/tests/protocols/1_before_power.md#t02-motor-alone), part B, and [test T04](../../dev/tests/protocols/1_before_power.md#t04-torque-of-the-motor-against-its-current) now, while its disc is free. No springs before both are good.
4. Screw the hub to the turning disc through the tooth gaps, half a turn on each screw in turns.
5. Clamp a screwdriver so that its tip nearly touches a tooth and turn the gear once. The gap changes by 0.10 mm at most, try it with the feeler gauge. More: loosen the hub, turn it by one third and try all three places.
6. Loosen the three hub screws once more, put a small drop of Loctite 243 on each tip and tighten them in the best place. Push the hub to the middle while you tighten.

**Good when:** The teeth swing 0.10 mm at most over a full turn, the notch of the plate is on the side of the motor plug, and the three heads stand 0.1 to 0.25 mm above the plate. One that stands higher has hit the bottom of its hole.

## Step 3: Make the two leads

**60 min**

> [!WARNING]
> Nothing is plugged in during this step. In the robot cable RED IS GROUND and gray is +24 V. Swapped, they kill the board. The motor lead does not go onto the motor yet: in step 4 you first find plus with a meter.

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [Motor plug, bare](https://www.aliexpress.com/item/1005008255764206.html) | 1 | bought |
| | Board plug, 6 pins, with its six wires | 1 | board page |
| | Board plug, 4 pins, with its four wires | 1 | board page |
| | [One-time thermal fuse](https://www.lcsc.com/product-detail/C3032538.html) | 1 | bought |
| | [Shrink sleeve, small sizes](https://www.aliexpress.com/item/1005008146302901.html) | a little | bought |
| | Robot cable | 1 | step 9 |

**Tools:** soldering iron · long nose pliers · polyimide tape · wire stripper · side cutter · meter

### 3a. Motor lead

![Step 3: Where the motor plug goes later](guide/step_03.jpg)

*Where the motor plug goes later. Do not plug it in now.*

![Step 3: Both leads, with their pins and lengths](guide/step_03b.jpg)

*Both leads, with their pins and lengths.*

1. Take the [two plugs with their wires](../../electrical/olga_board/BUILD_PCB.md#make-the-two-plugs) that you made for the board tests.
2. Cut the six wires of the 6 pin plug, so that the finished lead measures 50 mm from the motor plug to the board plug, 55 mm at most.
3. Lay the power cable from the box of the motor beside the bare plug, the same side up. Your wires go where its wires are: 5 and 6 (24 V) to red, 3 and 4 (GND) to black, 1 (CAN H) to white, 2 (CAN L) to blue. Red must sit on the contact that was plus in [test T02](../../dev/tests/protocols/1_before_power.md#t02-motor-alone).
4. Solder 5 and 6 straight into one big cup, 3 and 4 into the other. Solder 1 and 2 to the two loose small contacts, then push these into the plug. Put a short shrink sleeve over each joint.

### 3b. Robot lead with the thermal fuse

1. Cut the four wires of the 4 pin plug to 40 mm.
2. Make the [fuse lead](../../electrical/olga_board/docs/THERMAL_FUSE.md#make-the-lead) between wire 1 and a wire of 80 mm, cut from the rests. The page has 14 short steps. Do not skip the tape: the folded lead carries 24 V.
3. Leave the four ends free. In step 9 the long one goes to gray (24 V), wire 2 to RED (GND), 3 to white (A) and 4 to brown (B), at different heights.
4. Beep through the thermal fuse. No beep means that it has opened: take a new one.
5. Cut the robot cable to about 450 mm from its round plug, take 45 mm of the jacket off and insulate its four spare wires one by one.

**Good when:** The meter beeps from each contact to the right wire and to no other.

## Step 4: Motor test: find plus, feel the brake

**30 min**

> [!WARNING]
> Plus and minus swapped kills the motor. Do not skip part a, also if you copied the cable of the maker.

| No. | Part | Pieces | From |
|---|---|---|---|
| | Motor unit | 1 | step 2 |
| | Motor lead and robot lead | 1 each | step 3 |
| | Board, soldered and tested | 1 | [board page](../../electrical/olga_board/README.md) |

**Tools:** meter · 24 V bench supply with a current limit · USB cable with its 5 V wire cut · a PC · dry cardboard

### 4a. Find plus

1. Lay the tested board on dry cardboard. Push the robot lead and the board end of the motor lead into it, the motor end stays free.
2. Set the supply to 24 V and 0.5 A and switch it off. Clip plus to the wire of pin 1, the one with the thermal fuse, minus to pin 2. The other two wires touch nothing. Switch on.
3. Measure in the free motor plug: write down which big contact is plus. The two small contacts show about 2.5 V, never 24 V. Switch off and wait 10 seconds.
4. Plus of the lead must meet the contact that was plus when you turned the bare motor by hand in [test T02](../../dev/tests/protocols/1_before_power.md#t02-motor-alone). If not, change the two big contacts of the lead first.
5. Set the [jumper JP3](../../electrical/olga_board/README.md#jumpers) for your motor, take the supply off and plug the lead onto the motor. It is short, nothing may pull on it.

### 4b. Brake by hand

1. Hold the motor plate and turn the gear fast by hand. It must feel clearly heavier than without the board. That is the brake.
   **Careful:** If it does not feel heavier, stop here. The brake does not work, and no spring may go into this hand.
2. Clip the supply on again, 24 V with a limit of 0.5 A, and plug in the USB cable with its 5 V wire cut. Open the [Serial Monitor](../../software/firmware_ak/README.md#1-flash-it) and type `version`: you need [firmware 2.11 or newer](../../software/firmware_ak/README.md#1-flash-it). Type `status`: the brake must read 0.00 A.
3. [Type `listen`](../../software/firmware_ak/README.md#3-text-commands): about 500 messages in a second. No messages: switch off, swap wires 1 and 2 in the 6 pin board plug and try again. If it says `coarse`, type `motor setup` and answer yes twice.

### 4c. Which way does it turn

![Step 4: Turn the gear clockwise, as you look at its face](guide/step_04.jpg)

*Turn the gear clockwise, as you look at its face. It is the same turn for all three hands.*

1. [Type `direction`](../../software/firmware_ak/README.md#b-listen-and-teach-the-direction). Then turn the gear clockwise by hand, about a quarter turn, as you look at its face, and let go. You have 30 seconds.
2. After a second the board says: ok, stored. It adds that the angle grows or that it falls, both are right.
3. Type `direction` and make the same turn once more. Now the answer must begin with: `ok, the same as before`. If it says `ok, stored again`, one of the two turns went the wrong way round: do it again until it is the same as before.
   **Careful:** Do not go on before this is right. With the wrong direction the motor opens when it should close.
4. Switch off, wait 10 seconds, and take supply, USB cable and board off. The motor lead stays on the motor.

**Good when:** With the board on its lead the gear is clearly heavier to turn, and the second answer begins with "ok, the same as before".

## Step 5: Sectors and crown, without springs

**40 min**

> [!WARNING]
> Leave the springs in their box until step 8. Keep the body upright until the crown is on, the small bearings lie loose in it.

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Crown with its big bearings | 1 | step 1 |
| 2 | [Toothed sector](print/stl/Sector.stl) | 3 | printed |
| 3 | [Soft stop](print/stl/Stop_Pad.stl) | 3 | printed |
| 4 | [Steel core, M6 x 60](https://www.digikey.ca/en/products/detail/w%C3%BCrth-elektronik/970600611/6174895) | 3 | bought |
| 5 | [Ball bearing 6802, 15 x 24 x 5](https://www.mcmaster.com/5972K277/) | 3 | bought |
| 6 | [M4 x 35 countersunk screw](https://www.mcmaster.com/91294A202/) | 3 | bought |
| 7 | [M6 x 12 countersunk screw](https://www.mcmaster.com/91294A236/) | 3 | bought |
| 8 | [Wave washer, 24 mm](https://store.smalley.com/ssb-0095.html) | 3 | bought |

**Tools:** torque screwdriver · 4 mm hex key · 2.5 mm hex key · Loctite 243 · drill 3 mm · drill 3.2 mm, turned by hand · sandpaper 240

**How tight:** M6: 0.5 N m. M4: 0.5 N m, in turns.

### 5a. Sectors

![Step 5: One sector, seen from below: the steel core goes in from the toothed side, its screw from the narrow end](guide/step_05.jpg)

*One sector, seen from below: the steel core goes in from the toothed side, its screw from the narrow end.*

1. Push a steel core into the hexagon on the toothed side of each sector until it stops. Fix it from the narrow end with an M6 x 12, a small drop of Loctite 243 on its last threads.
2. Try a 6802 bearing on the narrow end. It slides on by hand, else sand the end. Take it off again.
3. Push a 3 mm drill into the small hole under each sector. Too tight: turn the 3.2 mm drill in by hand.

### 5b. Into the body

![Step 5: One pivot, from bottom to top: wave washer, small bearing, sector](guide/step_05b.jpg)

*One pivot, from bottom to top: wave washer, small bearing, sector.*

1. Lay a wave washer into each of the three round pockets of the body, then a 6802 bearing on it. Push the bearing down: it springs back. If it sticks, sand the pocket.
2. Lower a sector into each pocket, its narrow end through the bearing, the teeth toward the middle.

### 5c. Crown

![Step 5: The crown from below: a rubber stop slides into the slot beside each big bearing](guide/step_05c.jpg)

*The crown from below: a rubber stop slides into the slot beside each big bearing.*

![Step 5: The crown goes onto the body, IRIS on the side of the USB window](guide/step_05d.jpg)

*The crown goes onto the body, IRIS on the side of the USB window.*

1. Slide a rubber stop into the T-shaped slot beside each big bearing.
2. Set the crown on the body, both words to the front, IRIS on the side of the USB window. It goes on in three ways, only the words show the right one.
3. Put in the three M4 x 35 and tighten them in turns.

**Good when:** The line between crown and body is closed all round. Each steel core turns by hand by about a third of a turn without a tight place. At one end a rubber stop holds it, at the other end the crown.

## Step 6: Fingers and arms on

**15 min**

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Arm with its steel core | 3 | step 1 |
| 2 | [Finger, soft sleeve](print/stl/Finger_Sleeve.stl) | 3 | printed |
| 3 | [M6 x 12 countersunk screw](https://www.mcmaster.com/91294A236/) | 3 | bought |

**Tools:** torque screwdriver · 4 mm hex key · alcohol · sandpaper 240 · rubber band

**How tight:** M6: 0.5 N m.

### 6a. Fingers

![Step 6: One finger: the soft sleeve goes over the steel core](guide/step_06.jpg)

*One finger: the soft sleeve goes over the steel core.*

1. Wet a finger sleeve inside with a little alcohol and push it over the steel core until it lies on the arm. One that slides on without a firm push is too loose: print it again, a little hotter.

### 6b. Arms on

![Step 6: The arms go onto the sectors, one screw from above holds each of them](guide/step_06b.jpg)

*The arms go onto the sectors, one screw from above holds each of them.*

1. Try the neck of each arm in its bearing in the crown. It slides in by hand. Too tight: sand the round neck, not the ribs.
2. Set an arm on each sector, the ribs under it fit in one way only. Fix it from above with an M6 x 12, no Loctite yet: in step 8 the arms come off once more.
3. Push the three fingers together until they touch and put a rubber band round them.

**Good when:** The three fingertips touch under the rubber band.

## Step 7: Motor unit in, trial without springs

**60 min**

> [!WARNING]
> In part c the motor moves the fingers. Hands out, and nothing between the fingers.

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [M3 x 6 socket head screw](https://www.mcmaster.com/91290A111/) | 4 | bought |
| | Motor unit with its lead | 1 | step 4 |
| | Board, soldered and tested, with the robot lead | 1 | step 4 |

**Tools:** torque screwdriver · 2.5 mm hex key, long arm 80 mm or more · light grease · pencil · towel · 24 V bench supply with a current limit · USB cable with its 5 V wire cut · a PC · dry cardboard

**How tight:** M3 in plastic inserts: 0.3 N m, crosswise.

### 7a. Motor unit in

![Step 7: One tooth of the gear points at each screw hole of the motor plate, along the yellow lines](guide/step_07.jpg)

*One tooth of the gear points at each screw hole of the motor plate, along the yellow lines.*

![Step 7: The motor unit goes up through the foot, motor plug at the front left](guide/step_07b.jpg)

*The motor unit goes up through the foot, motor plug at the front left. Then the four screws.*

1. Put a thin film of light grease on the teeth of the gear.
2. Turn the gear until one tooth points at each of the four screw holes of the motor plate.
3. Lay the hand on its side and push the motor unit up through the foot, the motor plug at the front left.
4. It stops before the plate lies flat: push the point of a pencil between the three fingertips until it goes in. Never press hard.
5. Put in the four M3 x 6 from below and leave them one turn loose. Take the rubber band off.

### 7b. Let the gear find the middle

![Step 7: Fully open, about 150 mm: here the rubber stops hold the sectors](guide/step_07c.jpg)

*Fully open, about 150 mm: here the rubber stops hold the sectors.*

1. Pull one finger slowly outward as far as it goes and push it back, five times. The other two follow.
2. Close the hand and tighten the four screws.
3. Stop at five openings and move each finger to and fro. It has a little play of its own everywhere. No play: loosen the screws and do it again.
4. The way feels the same from closed to 150 mm. Find a tight place now: a burr on a tooth, or an insert that stands out.

### 7c. Trial run

![Step 7: About half open, before you type trial iris](guide/step_07d.jpg)

*About half open, before you type trial iris.*

1. Lay the hand on its side at the edge of the table, the crown level with the edge. The arms stand free beyond it.
2. Plug the board into the motor lead and lay it beside the foot on dry cardboard. Robot cable and USB cable are connected to nothing.
3. Push the fingers by hand to about half open, then take your hands away. Clip the supply to the robot lead while it is off, plug in the USB cable with its 5 V wire cut, and switch on 24 V with a limit of 1 A.
4. [Type `trial iris`](../../software/firmware_ak/README.md#c-first-run-without-springs). The fingers close first, then they open to their rubber stops, with 0.3 N m at most. If they open first, type `off`: the board has learned the wrong direction. Type `direction`, pull the fingers by hand about 5 cm apart, which turns the gear clockwise, and type `trial iris` again.
5. Read the answer. It must say good, and the tightest place is 0.3 N m or less.
6. Type `trial iris` once more, and `silent 1000` while it moves. Write the answer into the sheet of [test T07](../../dev/tests/protocols/2_brake_and_size.md#t07-first-run-size-and-mass), line C5.
7. Switch the 24 V off, wait 10 seconds and take supply, USB cable and board off.

**Good when:** Closed, all three fingertips touch. The hand ran over its full way with 0.3 N m or less. One finger stands 6 to 7 mm off: its sector is one tooth off. Put the rubber band on, take the motor unit out and push it in again.

## Step 8: Springs

**90 min**

> [!WARNING]
> Glasses on for the whole step. A wound spring turns its sector back fast when it slips. Keep your fingers out of the teeth and never between the three fingers.

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Toothed sector | 3 | step 5 |
| 2 | [Closing spring](https://www.acxesspring.com/pt076-970-8200-mw-rh-0750-n-in.html) | 3 | bought |
| 3 | Steel core, in the sector | 3 | step 5 |
| | Motor unit with its lead | 1 | step 7 |
| | Board, soldered and tested | 1 | step 7 |
| | Cable tie 2.5 x 99, open | 2 | step 9 |
| A | 3 mm drill as a pin | 3 | tools |
| B | 10 mm wrench | 1 | tools |

**Tools:** torque screwdriver · safety glasses · 10 mm open wrench · three drills 3 mm, about 61 mm long, as pins · tape · light oil · 4 mm hex key · 2.5 mm hex key, long arm 80 mm or more · Loctite 243 · pliers · pencil · strong string · steel ruler · phone for slow motion video · towel · dry cardboard · a second person

**How tight:** M4: 0.5 N m, in turns. M6: 0.5 N m. M3: 0.3 N m, crosswise.

### 8a. Take the hand apart

1. Close the hand. Take the four M3 x 6 out and lower the motor unit.
2. Take the three M6 x 12 on top of the arms out and lift the arms off.
3. Take the three M4 x 35 out, lift the crown off and take the three sectors out. The small bearings stay in the body.

### 8b. Three springs, one pivot after the other

![Step 8: One sector, seen from below: the spring goes over the narrow end, its upper leg into the groove under the teeth](guide/step_08.jpg)

*One sector, seen from below: the spring goes over the narrow end, its upper leg into the groove under the teeth.*

![Step 8: Sector and spring go into their pocket, the lower leg of the spring into the slot beside it](guide/step_08b.jpg)

*Sector and spring go into their pocket, the lower leg of the spring into the slot beside it.*

![Step 8: Cut through the pivot: the wrench turns the steel core counter-clockwise, and the drill goes in from below](guide/step_08c.jpg)

*Cut through the pivot: the wrench turns the steel core counter-clockwise, and the drill goes in from below.*

1. Oil a spring lightly and push it over the narrow end of a sector, its upper leg into the groove under the teeth.
2. Lower both into their pocket, the lower leg into the slot beside it.
3. Stand the body at the edge of the table, so that the small hole beside this pivot hangs over the edge. A second person holds the body.
4. Wrap tape round the cutting end of a 3 mm drill, and mark its shank 14 mm from the end. Push it up from below, shank first, lightly against the sector.
5. Turn the steel core counter-clockwise with a 10 mm wrench, seen from above, by about 80 degrees, until the drill slips into the sector. At the end of a 150 mm wrench that takes about 2 N.
   **Careful:** Let go of the wrench only when the drill is in up to the mark.

### 8c. Crown and arms on, no spring moves yet

![Step 8: The foot from below: crown and arms are on, the three drills still hold the sectors](guide/step_08d.jpg)

*The foot from below: crown and arms are on, the three drills still hold the sectors.*

1. Set the crown on, IRIS on the side of the USB window, and tighten the three M4 x 35 in turns.
2. Set the arms on, each with its M6 x 12 and a small drop of Loctite 243 on the last threads. Push the arm outward while you tighten it, then all three stand nearly alike.
3. The drills hold the sectors, so the fingers stand 2 mm apart.
4. Push two open cable ties through the two tunnels in the saddle on the rear wall, heads toward the side wall. Tape their ends flat to the wall. Nobody reaches the tunnels later, and the ties are closed only in step 9, when the motor unit is in.

### 8d. Drills out, motor unit in

![Step 8: The motor unit goes in, the drills are out and the fingers touch](guide/step_08e.jpg)

*The motor unit goes in, the drills are out and the fingers touch.*

1. Turn the gear until one tooth points at each screw hole of the motor plate.
2. Plug the board into the motor lead and connect it to nothing else. It stays there until step 9. It brakes only when the motor unit is in.
   **Careful:** From the first drill out until the motor unit is in, nothing slows a spring. Pull a finger only 1 to 2 mm.
3. Lay the hand on its side. Pull one finger a little outward on a loop of string, pull its drill out with pliers and let the finger back until it touches. Do the same with the other two.
4. Push the motor unit up, motor plug at the front left, a little toward the window when it passes the cable ties. If it stops, push the point of a pencil between the three fingertips until it goes in.
5. Lay the board beside the foot on dry cardboard, its plug toward the foot. Put in the four M3 x 6, one turn loose.
6. Open the hand 20 mm on the string and let it back slowly, five times. So the gear finds the middle.
7. Close the hand and tighten the four screws.

### 8e. First brake test, no power

![Step 8: 20 mm open, here the first brake test starts](guide/step_08f.jpg)

*20 mm open, here the first brake test starts.*

1. Hold the body with one hand. Pull one finger outward on the string until the hand is 20 mm open, each finger has then moved 9 mm. Film it with 240 pictures in a second and let the string go.
2. Count the pictures until the hand is closed: 26 to 36 with the brake (0.11 to 0.15 s), about 17 without it (0.07 s).
3. Right? Then the same from 40 mm, each finger 19 mm out: 51 to 73 with the brake (0.2 to 0.3 s), about 23 without it (0.1 s).
   **Careful:** If it is too fast even once, stop. Motor unit out, and look for the fault on the board with [test T05](../../dev/tests/protocols/1_before_power.md#t05-board-on-the-bench).

**Good when:** All three fingertips touch when the hand is closed, and it crept shut from 20 and from 40 mm.

## Step 9: Cable and board into the foot

**60 min**

> [!WARNING]
> The board comes off the motor lead in this step, so there is no brake. The tape round the fingers keeps the hand closed. The round plug is connected to nothing in this whole step. In the robot cable RED IS GROUND and gray is +24 V, the wrong way round may destroy the board. Keep the hot iron away from the printed foot and off your skin.

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | Board, soldered and tested | 1 | step 8 |
| 2 | [Robot cable, M8, 8 wires](https://www.digikey.ca/en/products/detail/same-sky-formerly-cui-devices/CDM818-08A-01FRA-1M-67/16682042) | 1 | bought |
| 3 | [Cable Grommet](print/stl/Cable_Grommet.stl) | 1 | printed |
| 4 | [Cable tie 2.5 x 99](https://www.digikey.ca/en/products/detail/panduit-corp/PLT1M-C0/280053) | 2 | bought |
| 5 | [M2 x 6 thread-forming screw](https://www.mcmaster.com/99461A915/) | 4 | bought |
| | Robot lead with its thermal fuse | 1 | step 3 |

**Tools:** soldering iron · shrink sleeve · long pliers · small screwdriver for the M2 · tape · polyimide tape in strips of 5 mm · tweezers · side cutter · luggage scale · meter

**How tight:** M2 in plastic: snug, no more.

### 9a. Robot cable in and soldered

![Step 9: The cable goes in from outside through the rear wall, the soft grommet sits in the hole](guide/step_09.jpg)

*The cable goes in from outside through the rear wall, the soft grommet sits in the hole.*

1. Wrap tape round the three closed fingers. Then take the board off the motor lead.
2. Put the grommet on the robot cable.
3. Push the cable from outside through the hole in the rear wall, between the ends of the two open ties, until it comes out at the bottom of the foot.
4. Solder the four wires of the robot lead on, a shrink sleeve over each joint. The long wire with the thermal fuse goes to gray, 3 seconds at most. Pin 2 goes to RED, pin 3 to white, pin 4 to brown.
5. Beep from the board plug to the round plug: pin 1 to 5, 2 to 8, 3 to 1, 4 to 2, and no other pair.

### 9b. Cable tied

![Step 9: The cable inside, with the front of the body cut away and without the motor: both ties hold it on the saddle](guide/step_09b.jpg)

*The cable inside, with the front of the body cut away and without the motor: both ties hold it on the saddle.*

1. Pull the cable back until its jacket ends about 28 mm inside the wall, and press the grommet in.
2. Close both ties round the cable with long pliers from below, heads toward the side wall. Cut the tails.
3. Pull the cable with 50 N on the luggage scale. It must not move in its ties.

### 9c. Board in

![Step 9: The board goes up onto its four posts, USB socket at the window](guide/step_09c.jpg)

*The board goes up onto its four posts, USB socket at the window.*

1. Lead the motor wires straight down at the front left.
2. Put both [JP1 shunts](../../electrical/olga_board/README.md#jumpers) on, the way your robot needs them. Plug both leads into the board now, later there is no room. Bend the wires flat right above the plugs, only 5 mm are free there.
3. [Bind the thermal fuse onto the resistor R11](../../electrical/olga_board/docs/THERMAL_FUSE.md#lay-it-on-r11) with two strips of polyimide tape and lay its two wires flat. Nothing may stand higher than 12 mm above the board.
4. Push the board up onto its four posts. Start all four screws from below, then tighten them. One misses its post: open that hole of the board to 2.5 mm.
5. Take the tape off the fingers.

**Good when:** The meter reads 3 to 6 kohm between pin 5 (gray) and pin 8 (red) of the round plug, and the cable does not move.

## Step 10: USB flap

**2 min**

![Step 10: USB flap](guide/step_10.jpg)

![Step 10: The flap from inside, with its pin](guide/step_10b.jpg)

*The flap from inside, with its pin.*

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [USB Flap](print/stl/USB_Flap.stl) | 1 | printed |

1. Push the pin of the soft flap into the small round hole beside the USB window, until it snaps in.
2. Press the flap flush.

**Good when:** It sits flush all round and opens with a fingernail.

## Step 11: First tests on the bench

**120 min**

> [!WARNING]
> Glasses on, hands out when the power is on. If only the motor driver stops while the 24 V stay on, the springs shut the hand in 0.05 to 0.25 seconds. From wide open the blow comes close to what the printed arms can take. Look at the arms around the steel cores of the fingers and at every tooth after that. A plug goes in or out only with the 24 V off, after 10 seconds, and with the hand closed.

**Tools:** vise with soft jaws · 24 V bench supply with a current limit · USB cable with its 5 V wire cut · luggage scale · strong string · soft foam block · safety glasses · bench cable · meter · phone for slow motion video

### 11a. By hand, no power

![Step 11: Closed and not on the robot yet](guide/step_11.jpg)

*Closed and not on the robot yet.*

1. Go through the list ["Check by hand, before any power"](#check-by-hand-before-any-power) at the end of the guide.
2. Lay the closed hand loose on the table. Lay a loop of string round one finger, close to the arm, and pull it outward with the luggage scale. At 21 to 37 N the hand starts to open (calculated).
3. Close the hand and clamp the foot in a vise with soft jaws, only as tight as it needs.

### 11b. First run with power

1. Plug the [bench cable](../../bom/TOOLS.md) onto the robot cable and clip the supply to it while it is off: plus to pin 5, minus to pin 8. Find the two wires with the beeper, never by color.
2. Plug in the USB cable with its 5 V wire cut. Take your hands away from the fingers and switch on, 24 V with a limit of 1 A.
3. [Type `home iris`](../../software/firmware_ak/README.md#e-all-springs-in-home). The fingers close gently, open slowly to their stops, close until they meet, and open a little, to 12 mm. There an empty hand waits. It takes less than 20 seconds. A wrong move: type `stop` or switch the power off.
4. Type `status`. It must show springs between 0.8 and 1.2 x drawing.
5. Do the first slow moves: [test T07, part A](../../dev/tests/protocols/2_brake_and_size.md#t07-first-run-size-and-mass).

### 11c. Brake test with power

![Step 11: Fully open at 150 mm, where the last brake test starts](guide/step_11b.jpg)

*Fully open at 150 mm, where the last brake test starts.*

1. Open the hand to 40 mm and pull the robot cable off the supply: [test T06, stage 2](../../dev/tests/protocols/2_brake_and_size.md#t06-closing-without-power). The hand must creep shut, as in step 8.
2. Only if that was right: the same from 80 mm, the first time with a soft foam block between the fingers, then from 150 mm.
3. Do the same with the switch of the supply: test T06, stage 3.
4. Parts B and C of test T07 wait for another day, before the robot: about two hours. Stop at the first "no".

**Good when:** The hand creeps shut every time the power goes, from 150 mm in 1.0 to 1.4 seconds (calculated). If it snaps shut even once, stop, leave it closed, switch the 24 V off and look at the arms and at every tooth.

## Step 12: Robot plate on the robot

**10 min**

> [!WARNING]
> The robot stands still, its stop button is pressed and its tool power is off. An older UR5 (CB3) has threads of only 6 mm: grind the four screws to 9.0 mm for it, with glasses on. CR3, UR3e and UR5e have 8 mm by their manuals.

![Step 12: Robot plate on the robot](guide/step_12.jpg)

![Step 12: The side toward the robot, with the pin and the printed ring](guide/step_12b.jpg)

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
5. Lay the plate on, pockets up, and fix it with four M6 x 10 low head screws. It stays on the robot, OLGA Link and OLGA Rail fit on it too.
6. If the plate sits half a turn round, the hand still fits. The cable then leaves on the other side.

**Good when:** The plate lies flat on the flange, no light shows under it.

## Step 13: Gripper onto the robot plate

**5 min**

> [!WARNING]
> The hand is closed, nothing is in the fingers, the stop button is pressed, the tool power is off, and nobody stands under the hand. No power tool: the plastic beside the strips is thin. Do not pull the foot down with the screws.

![Step 13: The foot goes straight down over the robot plate, cable to the rear](guide/step_13.jpg)

*The foot goes straight down over the robot plate, cable to the rear.*

![Step 13: Seen from below, without the robot: two screws on each side](guide/step_13b.jpg)

*Seen from below, without the robot: two screws on each side. The foil goes into the gap between plate and foot.*

| No. | Part | Pieces | From |
|---|---|---|---|
| 1 | [M4 x 10 countersunk screw](https://www.mcmaster.com/91294A190/) | 4 | bought |

**Tools:** 2.5 mm hex key · Loctite 222 · meter · kitchen foil · cable tie or tape · cloth

**How tight:** M4: 1.0 N m, crosswise, by hand key only.

1. Close the hand. Put the foot over the plate, cable to the rear. It must sit flat without force.
2. Look past each side screw. Fill a gap between foot and plate with strips of aluminum foil, else the screw bends the wall for as long as the hand is mounted.
3. Put in four new M4 x 10 through the metal strips, each with a small drop of Loctite 222 on its tip. Wipe the rest off, it can crack plastic.
4. [Check the port of the robot](../../dev/tests/protocols/1_before_power.md#t01-checks-before-the-first-power) once with a meter, by pin number: +24 V on pin 5, GND on pin 8. Then switch the tool power off and wait 10 seconds.
5. Plug the cable in. Lay the rest in a flat coil beside the foot and tie it there. Never tie it to the arm behind the last joint, it would wind up and tear.
6. Set the collision limit of the robot to the lowest force that it offers.
7. Go on with ["First run on the robot"](#first-run-on-the-robot) below the steps.
8. After one day and after one week tighten the screws again, see ["Tighten again"](#tighten-again) below the steps.

**Good when:** The foot lies on the plate all round, the four heads are flush in their strips. When the tool power comes on, nothing moves. The hand never homes by itself: send the command for it, with everybody's hands away.

# Good to know

## Check by hand, before any power

Do this at the start of step 11. The board is plugged into the motor lead, the robot cable is connected to nothing, and no USB cable is in. Wear glasses. One "no" means: do not switch on.

To open the hand, lay a loop of string round one finger, close to the arm, and pull it outward. The other two fingers follow. Your own fingers never go between them.

- [ ] Closed, all three fingertips touch. One wrong tooth puts a finger 6 to 7 mm off.
- [ ] The hand closes by itself from 40 mm. Let the string back slowly.
- [ ] The fingers move without a hard spot up to 40 mm. Do not pull them wider now.
- [ ] No arm touches the crown, the gap is the same all round.
- [ ] Seen from below, no wire is pinched between board and posts, and none touches the motor.
- [ ] The robot cable stays where it is when you pull with 50 N.
- [ ] Every screw is tight. Paint a line across head and part, so you see later if one has turned.

<!-- source: 50 N: dev/tests/protocols/1_before_power.md, T01 B8. 6 to 7 mm: one tooth of the sector (8.6 degrees) at the fingertip, mechanical/iris/table.py -->

## The first tests, in this order

Do not change the order. Each line makes the next one less dangerous. Every test has its own page with a sheet to fill in: [test plan](../../dev/tests/README.md).

| When | Test |
|---|---|
| Before step 1 | [Motor alone, T02](../../dev/tests/protocols/1_before_power.md#t02-motor-alone), part A, and [board alone, T05](../../dev/tests/protocols/1_before_power.md#t05-board-on-the-bench), parts A, C, D and E |
| Step 2c | T02, part B, and [how hard the motor pushes, T04](../../dev/tests/protocols/1_before_power.md#t04-torque-of-the-motor-against-its-current) |
| Step 4b and c | T05, part G: motor on the board, no springs |
| Step 7c | Trial run without springs, and line C5 of [T07](../../dev/tests/protocols/2_brake_and_size.md#t07-first-run-size-and-mass) |
| Step 8e | First brake test without power, from 20 and 40 mm. OLGA Iris has no weak springs, so it starts only 20 mm open |
| Step 9c | T05, parts B and F: the robot cable |
| Step 11a | [T01, part B](../../dev/tests/protocols/1_before_power.md#t01-checks-before-the-first-power): checks with all springs |
| Step 11b and c | T07, part A, then [T06](../../dev/tests/protocols/2_brake_and_size.md#t06-closing-without-power), stages 2 and 3, then T07, parts B and C |
| Before the robot | [Force](../../dev/tests/protocols/4_force.md), and [power cut with a part](../../dev/tests/protocols/4_force.md#t16-is-the-part-held-after-a-power-cut) |

**Plugs:** switch the 24 V off, wait 10 seconds, then plug in or unplug, with the hand closed. Never connect a normal USB cable while the 24 V are on, use the one with its 5 V wire cut. Plugging USB in can restart the board, and then an open hand snaps shut.

## First run on the robot

**First a grip from your PC,** on the bench: [the first 10 minutes](../../software/README.md#the-first-10-minutes). Then the robot:

1. Enter mass and tool point: [Dobot CR3](../../software/robot/dobot_cr3/README.md) or [Universal Robots](../../software/robot/ur/README.md). OLGA Iris has 1.50 kg, its center of mass is 75 mm above the robot flange and its fingertips 170 mm (calculated).
2. Set the speed of the robot to 10 % and its collision limit to the lowest force that it offers.
3. Everybody's hands are away. Switch the tool power on. Nothing moves, the hand never homes by itself. It keeps the homing from the bench.
4. If it says "home it first": close the hand, plug in the USB cable with its 5 V wire cut, and type `home iris`. **The fingers move for up to 20 seconds.** Then activate the hand.
5. Move with an empty hand first. One person stands at the stop button, nobody else in reach.
6. Grip a soft round block of 60 to 80 mm with 10 N for each finger, and lift it 50 mm.
7. Your first tube: empty, plastic, free on the table, with room all round, and at most 50 N from the side at a fingertip. See [test T25](../../dev/tests/protocols/8_standing_tubes.md).

<!-- source: 10 %, 50 N: SAFETY.md. 1.50 kg, 75 and 170 mm: mechanical/cadkit/asm.py iris mass. 10 N: our own start value, a third of what calc.py gives for hours -->

## Limits of this hand

The firmware keeps the limits of the motor by itself. You need this table for your grips, and when you write your own program.

| What | Limit |
|---|---|
| Opening before a grip | About 10 mm wider than the part. If the motor driver stops, the springs shut the hand in 0.05 to 0.25 s. From wide open the blow comes close to what the printed arms can take. Look at the arms around the steel cores of the fingers and at every tooth before you go on |
| Force of each finger, as long as you like | 22 N closed, 23 N at 40 mm, 27 N at 80 mm, 37 N at 120 mm, 46 N at 150 mm. Only on parts over 140 mm it can press a little harder for a short time, up to 50 N |
| One finger touches alone | At most 1.05 N m of motor torque closed, 0.85 at 80 mm and 0.3 at 150 mm, until all three touch. One motor moves all three fingers, so this finger takes the force of all three. Never close the hand on a fixed part that only one finger can reach |
| No power | The springs hold with 5 N closed and 11 N at 80 mm for each finger, after friction. That is enough for 0.1 kg below 40 mm, 0.2 kg at 40 mm and 0.3 kg at 80 mm, for a smooth part. Plan with half, see [SAFETY.md](../../SAFETY.md#how-heavy-a-part-may-be) |
| Last 6 mm before both ends | 30 rpm, 1.5 N m when it opens and 1.2 N m when it closes. Homing 10 rpm |

An empty hand waits at 12 mm or less, or about 10 mm wider than the next part. The motor does not get too warm at any opening (calculated), but if the motor driver stops, the springs shut the hand at once.

<!-- source: mechanical/iris/calc.py and motion.json -->

## Five rules for the whole build

1. **Inserts: 240 °C, slow, and stop early.** A sector turns right above the four M3 inserts. One that stands out stops the hand.
2. **Glue: only the gear, the foot strips, the big bearings and the steel cores of the fingers.** Clean both faces with alcohol. Try every glued part dry first. Loctite 638 opens again only with heat.
3. **Torque: use the value of the step, never more.** Plastic under a screw head slowly gives way. A tighter screw does not hold better, it breaks the part.
4. **Threadlocker: only metal in metal.** Loctite 243 (blue) on the screws of motor and hub, on the M6 x 12 under the sectors and on the M6 x 12 on top of the arms. Loctite 222 (purple) on the four side screws of the foot. None on screws in plastic inserts. Keep it off the plastic, it can crack it.
5. **Dust: keep it out of the bearings.** Drill, sand and clean the printed parts before the first bearing comes out of its bag. Sand PET-CF wet or wear a dust mask, the dust holds carbon fibers.

**One high torque:** 5 N m (robot plate) is a push of 50 N, 100 mm away from the screw. A luggage scale shows you this force.

## Service

Put the part down, close the hand, switch the power off and wait 10 seconds. Then take the gripper off its plate.

**Change a finger sleeve.** Pull the old one up and off. Wet the new one inside with a little alcohol and push it on until it lies on the arm. All three together, so they have the same grip.

**Take the motor out.** Arms, springs and crown stay as they are, the springs press the three fingers together.

1. Wrap tape round the three closed fingers. Then the board comes out: four screws, both plugs. Without the board there is no brake, so the tape stays on until the board is plugged in again.
2. Cut the two cable ties, pull the grommet out of the wall and draw the cable back until its jacket is flush with the inside of the wall.
3. Take the four M3 x 6 out from below and lower the motor unit.
4. Back in: first put two new, open cable ties into the saddle. Then go on as in step 8, part d, from the line where the motor unit goes up, and as in step 9, parts b and c.
5. Home again: `home iris`.

**Open the crown,** for a spring, a sector or a bearing.

1. Take the motor out as above.
2. Pull each finger 1 to 2 mm outward on a loop of string and push its 3 mm drill up into the small hole. Now no spring moves.
3. Take the three M6 x 12 and the arms off, then the three M4 x 35 and the crown.
4. To let a spring go: hold the steel core with the 10 mm wrench, pull the drill out and turn slowly back. Glasses on.
5. Back together as in step 8, parts b to e.

## Tighten again

Plastic settles in the first hours. Use the torque values of the steps, with the hand closed and the tool power off.

| When | What |
|---|---|
| After one day | The three M4 of the crown (0.5 N m). The four side screws of the foot. The four M3 of the motor plate: they stand above the board, so wrap tape round the fingers and take the board out first |
| After one week | The crown and the side screws once more |
| After every crash | Look at the foot, its four side screws, the arms and every tooth. Search for cracks and white lines |

Never take two arms off at the same time while the springs are in. The last finger then moves 2 mm over the middle, and the other arms no longer go on.

## Care and parts that wear

| Part | What to do | When |
|---|---|---|
| Springs | Change all three, also when they look good | after 200,000 full strokes, about 200 working days with 1,000 grips a day |
| Finger sleeves | Wipe with alcohol. Change them when they are smooth or cut | when a part slips |
| Teeth | Motor out. Look at every tooth, wipe the old grease off and put a thin film of light grease on the gear | once a year, and after every snap |
| Rubber stops | Look at them when the crown is off | when the springs are changed |
| Chips | Point the fingers down, then wipe crown and arms. Blow only outward, never into the gap under the arms | every day when you work with chips |
| Brake | Short brake test, see [T21](../../dev/tests/protocols/7_wear_and_samples.md). A broken brake does not show in normal use | every 10,000 grips |

The numbers are calculated.

<!-- source: 200,000: calculated spring life, mechanical/iris/calc.py. 10,000: dev/tests/protocols/7_wear_and_samples.md, T21 step 6 -->

## When something is wrong

| What you see | Why | What to do |
|---|---|---|
| The crown does not lie flat on the body | A big bearing stands out, a sector is not all the way down, or the crown is turned | Look which pivot stands high. IRIS belongs on the side of the USB window. Still not flat: file the three round noses under the crown a little |
| A sector is heavy to turn, without gear | Glue or dust in a big bearing, or the small bearing stands crooked | Crown off. Turn each bearing alone |
| The motor unit does not go in | The teeth stand on the teeth of a sector | Look at the four screw holes and the gear once more, then use the pencil between the fingertips |
| One finger stands 6 to 7 mm off | Its sector is one tooth off | Motor unit out, push all three fingers together, and in again |
| The hand is heavy at one place | A tooth has a burr, or an insert stands out under a sector | Find the place without springs. Cut the burr off with a blade |
| A finger has no play of its own | The gear stands too near to one sector | Loosen the four M3 x 6 and do step 7, part b, again |
| An arm does not go all the way down | Its three ribs are too thick for the grooves of the sector | Scrape the sides of the ribs a little |
| One finger wobbles | The glue of its steel core did not hold | Take this arm off, only this one. Pull the steel core out, clean both faces and glue it again as in step 1, part d |
| The fingers do not open to 150 mm | A rubber stop stands out of its slot | Crown off, push it home |
| The fingers open when they should close | The motor turns the other way round than the board thinks | Type `off`. Then do step 4, part c, again |
| It snaps shut, even once | The brake does not work | Leave it closed. Look at every tooth. Then test the [board](../../electrical/olga_board/README.md) again |
| Homing stops with "travel or springs do not fit" | It was homed as another hand, a spring is missing, or a sector is one tooth off | Close the hand and switch off. Look at the fingertips and the springs, then type `home iris` with all hands away |
| The board or the motor is new | The board does not know yet which way its motor turns. It would stop the first `home` with a fault | Teach it first: [A new board or a new motor in a finished hand](../../software/firmware_ak/DETAILS.md#a-new-board-or-a-new-motor-in-a-finished-hand) |

All messages of the board: [Faults and what to do](../../software/firmware_ak/README.md#5-faults-and-what-to-do).
