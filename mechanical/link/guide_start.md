# Build OLGA Link

OLGA Link is the hand with swinging arms and a cam disc, for bins and narrow places. This page takes you from a table full of parts to a hand on the robot, in <!--=link.steps-->15<!--/--> steps with pictures.

> **Status: designed, not built, not tested.** You may be the first to build it. Every number here is calculated or guessed. Stop when something does not fit as described, and look for the reason.

![OLGA Link, the arm gripper: a black printed body with two slim fingers on parallel arms, half open](../../docs/img/link_hero.jpg)

| | |
|---|---|
| Parts | <!--=link.printed_pieces-->27<!--/--> printed, <!--=link.metal_pieces-->9<!--/--> made of metal, <!--=link.bought_pieces-->102<!--/--> bought |
| Finished hand | <!--=link.mass_kg-->1.27<!--/--> kg, opens <!--=link.opening_mm-->140<!--/--> mm |
| Price of all parts, bought new | C$<!--=link.cost_all_cad-->1,057<!--/--> |

**Read first:** [SAFETY.md](../../SAFETY.md) · [Print the parts](../PRINT.md) · [Order the metal parts](../ORDER_METAL.md) · [Parts list](../../bom/README.md) · [How the drive works](../../subsystems/drive_link.md)

> [!WARNING]
> The two springs always pull the hand closed, also without power. A locked spring cartridge stores about 140 N, in the hand it pushes with up to 170 N. Wear glasses when you handle it, never look along it, and lock it before you work on the arms. With 24 V on, keep your hands away from an open hand.

> [!WARNING]
> **From step 12 on nobody opens the arms with their hands.** The spring block with its handle does that, or two loops of string, and only while the tested board is plugged into the motor lead. Then the turning motor feeds the brake, and the hand should creep shut when something slips. Without the board nothing slows it down. Nobody has tried this brake yet, so your fingers never go between the arms or between the fingers of the hand.

## How long it takes

About <!--=link.build_h-->10<!--/--> hours of work with your hands, the sum of the times in the steps below. It is a guess, nobody has built one yet.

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

{printed_parts}

### Metal parts

How to order and measure them is on the page [Order the metal parts](../ORDER_METAL.md). Prices are guesses, nobody has sent us a quote yet.

{metal_parts}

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

{bench_tools}

To make the print files:

    python mechanical/cadkit/printing.py <full path of mechanical/link/bench>

## Tools

- Hex keys 1.5, 2, 2.5 and 4 mm. The 4 mm key must be long.
- A small torque screwdriver, 0.2 to 1.2 N m. Two kinds of screws need more: 1.5 N m (M4 of the lever plates) is a push of 15 N, 100 mm away from the screw, 5 N m (M6 of the robot plate) is a push of 50 N there. A luggage scale shows you these forces.
- Soldering iron at 250 °C or less, with tips for M3 and M5 inserts. An insert is a brass thread that you melt into the plastic.
- Drills 5 and 8 mm. A drill press with a drill vise and a 90 degree countersink only when the lever plates come plain. Order them with the countersinks cut, as one LEFT and one RIGHT plate, then you do not need it.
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
| Depth of the threaded holes in the front ring of the motor, with a thin rod | 4.8 mm or more, 5.0 by the drawing of the maker. Put your screws through the motor plate later: they must stand out 0.1 mm less than this depth | Grind the tips of the screws. Under 4.5 mm: ask for help before you order the motor plate |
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
