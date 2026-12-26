# Build OLGA Rail

OLGA Rail is the hand with two jaws on steel rails, for a table and for parts that must sit straight. This page takes you from a table full of parts to a hand on the robot, in <!--=rail.steps-->15<!--/--> steps with pictures.

> **Status: designed, not built, not tested.** You may be the first to build it. Every number here is calculated or guessed. Stop when something does not fit as described, and look for the reason.

![OLGA Rail, the parallel gripper: a black printed body with two fingers that slide on steel rails, half open](../../docs/img/rail_hero.jpg)

| | |
|---|---|
| Parts | <!--=rail.printed_pieces-->19<!--/--> printed, <!--=rail.metal_pieces-->10<!--/--> made of metal, <!--=rail.bought_pieces-->152<!--/--> bought |
| Finished hand | <!--=rail.mass_kg-->1.40<!--/--> kg, opens <!--=rail.opening_mm-->140<!--/--> mm |
| Price of all parts, bought new | C$<!--=rail.cost_all_cad-->1,210<!--/--> |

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

{printed_parts}

### Metal parts

How to order and measure them is on the page [Order the metal parts](../ORDER_METAL.md). Prices are guesses, nobody has sent us a quote yet.

{metal_parts}

## Print these bench tools first

| Tool | What it is for |
|---|---|
| **Length Bar** | A flat bar of 140.0 mm, as long as the distance of the outer rail screws. Measure it with a caliper when it is cold. Under 139.75 mm: scale both shells in the slicer, for example by 100.3 % when 0.4 mm are missing. The shells print for 19 hours, this bar for 22 minutes |
| **Rack Gauge** | A flat piece that lies under the far end of the jaw plate, on a sheet of glass. It comes out 3.0 mm thick: rub it on sandpaper until a caliper says 2.95. You push the rack down on the glass and then tighten it. So the teeth of both racks stand at the same height |
| **Spring Stretcher** | A flat bar with two notches. It holds the thick spring as long as the thin one while you turn the plugs in |

<!-- source: mechanical/rail/tools.py -->

{bench_tools}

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
