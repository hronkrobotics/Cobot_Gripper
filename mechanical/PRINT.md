# Print the parts

**CAD and design complete, initial prototyping underway.** Print the coupon and the small parts now, the shells last. Times and grams come from the slicer.

**Printer:** any printer with a bed of 220 x 220 mm, a hardened nozzle of 0.4 mm and 280 °C. **Plastic:** PET-CF for the hard parts, TPU 95A for the soft ones.

**Settings for PET-CF:** nozzle 280 °C, bed 85 °C, layers 0.2 mm, 5 walls, 100 % fill, fan off, no supports. They are already inside the files below, made for a Flashforge Adventurer 5M (PET-CF) and a Bambu Lab A1 (TPU). Another printer: [load them by hand](#printer-and-settings). Dry the filament first, [12 hours for PET-CF](#dry-the-filament).

Open each file in Flash Studio, Bambu Studio or Orca Slicer and print it, in this order:

1. The test coupon of your hand, about an hour. It shows if your holes come out too small.
2. The bench tools. You need them while you build. OLGA Iris has none.
3. The plates with the small parts.
4. The shells last, for OLGA Iris Body and Crown. Measure your bearings (Link), rails (Rail) or springs (Iris) before that.

> [!WARNING]
> Stay near a running printer, one plate runs for many hours. Put a smoke alarm in the room, and keep paper and cloth away from the printer.

## OLGA Link

**First the test coupon:** [print this plate](print_coupon/link/print/plates/link_coupon_plate_1_PET-CF_0.4.3mf), then [check your holes](print_coupon/README.md).

<!-- table link print_plates -->
| Open this file | Parts on it | Plastic | Time | Filament |
|---|---|---|---|---|
| [Plate 1](link/print/plates/link_plate_1_PET-CF_0.4.3mf) | Back Shell, Knuckle Seat, Spring Tube, Centring Ring | PET-CF | 7 h 42 | 118 g |
| [Plate 2](link/print/plates/link_plate_2_PET-CF_0.4.3mf) | Front Shell, 2 x Hard Finger 62 | PET-CF | 8 h 59 | 157 g |
| [Plate 3](link/print/plates/link_plate_3_PET-CF_0.4.3mf) | Inner Arm Left, Outer Arm Left, Rear Door, Spring Post, Lever Cover Right, Lever Cover Left | PET-CF | 7 h 19 | 121 g |
| [Plate 4](link/print/plates/link_plate_4_PET-CF_0.4.3mf) | Inner Arm Right, Outer Arm Right, Knuckle Seat, Spring Post, Spring Tube | PET-CF | 7 h 17 | 120 g |
| [Plate 5](link/print/plates/link_plate_5_TPU_95A_0.4.3mf) | 2 x TPU Pad 62, Rim Guard, USB Flap, Cable Grommet, 4 x Pin Cap | TPU 95A | 1 h 25 | 10 g |

All plates one after the other: 32 h 42, 527 g.

<!-- /table -->

**Bench tools**

<!-- table link bench_plates -->
| Open this file | Parts on it | Plastic | Time | Filament |
|---|---|---|---|---|
| [Plate 1](link/bench/print/plates/link_bench_plate_1_PET-CF_0.4.3mf) | Spring Block | PET-CF | 5 h 02 | 70 g |
| [Plate 2](link/bench/print/plates/link_bench_plate_2_PET-CF_0.4.3mf) | Cam Trial | PET-CF | 2 h 32 | 41 g |
| [Plate 3](link/bench/print/plates/link_bench_plate_3_PET-CF_0.4.3mf) | Arm Jig | PET-CF | 1 h 23 | 20 g |
| [Plate 4](link/bench/print/plates/link_bench_plate_4_PET-CF_0.4.3mf) | Hold Block, Pin Gauge | PET-CF | 1 h 29 | 22 g |

All plates one after the other: 10 h 26, 152 g.

<!-- /table -->

## OLGA Rail

**First the test coupon:** [print this plate](print_coupon/rail/print/plates/rail_coupon_plate_1_PET-CF_0.4.3mf), then [check your holes](print_coupon/README.md).

Before the shells: the rails must be 149.5 to 150.5 mm long, and the printed **Length Bar** 139.75 mm or more. If not, see [these sizes](rail/BUILD.md#measure-these-things-first).

<!-- table rail print_plates -->
| Open this file | Parts on it | Plastic | Time | Filament |
|---|---|---|---|---|
| [Plate 1](rail/print/plates/rail_plate_1_PET-CF_0.4.3mf) | Back Shell | PET-CF | 9 h 31 | 154 g |
| [Plate 2](rail/print/plates/rail_plate_2_PET-CF_0.4.3mf) | Front Shell | PET-CF | 9 h 20 | 152 g |
| [Plate 3](rail/print/plates/rail_plate_3_PET-CF_0.4.3mf) | 2 x Hard Finger 62 | PET-CF | 4 h 12 | 76 g |
| [Plate 4](rail/print/plates/rail_plate_4_PET-CF_0.4.3mf) | 2 x Nose, Centring Ring, 4 x Spring Plug | PET-CF | 0 h 54 | 10 g |
| [Plate 5](rail/print/plates/rail_plate_5_TPU_95A_0.4.3mf) | 2 x TPU Pad 62, USB Flap, Cable Grommet, 2 x Stop Closed, 2 x Stop Open | TPU 95A | 1 h 13 | 9 g |

All plates one after the other: 25 h 09, 402 g.

<!-- /table -->

**Bench tools**

<!-- table rail bench_plates -->
| Open this file | Parts on it | Plastic | Time | Filament |
|---|---|---|---|---|
| [Plate 1](rail/bench/print/plates/rail_bench_plate_1_PET-CF_0.4.3mf) | Spring Stretcher, Length Bar, Rack Gauge | PET-CF | 1 h 21 | 21 g |

All plates one after the other: 1 h 21, 21 g.

<!-- /table -->

## OLGA Iris

**First the test coupon:** [print this plate](print_coupon/iris/print/plates/iris_coupon_plate_1_PET-CF_0.4.3mf), then [check your holes](print_coupon/README.md).

Print plates 3, 4 and 5 first. Then measure one spring and the steel cores: [six sizes](iris/BUILD.md#measure-these-things-first). Plate 1 and plate 2 come last, one after the other on the same printer and from the same spool. Body and Crown then shrink the same way and fit on each other.

<!-- table iris print_plates -->
| Open this file | Parts on it | Plastic | Time | Filament |
|---|---|---|---|---|
| [Plate 1](iris/print/plates/iris_plate_1_PET-CF_0.4.3mf) | Body | PET-CF | 13 h 24 | 227 g |
| [Plate 2](iris/print/plates/iris_plate_2_PET-CF_0.4.3mf) | Crown | PET-CF | 7 h 02 | 121 g |
| [Plate 3](iris/print/plates/iris_plate_3_PET-CF_0.4.3mf) | 3 x Arm, 3 x Sector | PET-CF | 13 h 42 | 243 g |
| [Plate 4](iris/print/plates/iris_plate_4_PET-CF_0.4.3mf) | Centring Ring | PET-CF | 0 h 08 | 2 g |
| [Plate 5](iris/print/plates/iris_plate_5_TPU_95A_0.4.3mf) | 3 x Finger Sleeve, 3 x Stop Pad, USB Flap, Cable Grommet | TPU 95A | 4 h 11 | 29 g |

All plates one after the other: 38 h 28, 623 g.

<!-- /table -->

OLGA Iris needs no printed bench tools. For the motor tests of every hand print the [Torque Lever](../dev/tests/README.md#printed-helpers-rigs).

Single files, to print a part again: `print/stl/` in the folder of each hand. Other fingers, a camera bracket and an adapter for bigger robots: [options](options/README.md).

---

# Good to know

## Print the test coupon first

Every printer makes holes a little too small, and each one a different amount. In these hands 0.1 mm decides if a bearing fits. The coupon is one small print with pieces cut out of the real parts, in the same position on the bed. Each hand has its own.

![Test coupon of OLGA Link: small pieces of the real parts with numbers, and a row of rings for the bearing](print_coupon/coupon_link.jpg)

Print it with the same printer, nozzle, plastic and settings as the real parts. Let it cool. Then do three things:

1. **Find your number.** Try a bearing (Link, Iris) or a dowel pin (Rail) in a row of holes. The first hole that takes it tells you which **X-Y hole compensation** to type into the slicer.
2. **Try every piece.** Each number has a line in a table: what to put in, what is good, and what to do when it does not fit. The piece for the metal foot strip waits until the metal parts are here.
3. **Practice inserts and glue.** You melt in the first inserts and glue the first bearing here, where a mistake costs a few cents.

The files and all tables: **[print_coupon](print_coupon/README.md)**.

After the coupon of OLGA Link or OLGA Rail print one Hard Finger 62 and one TPU Pad 62. Click the pad in and pull on it. This tests both plastics. The coupon of OLGA Iris has a piece of its soft finger on a second plate.

<!-- source: mechanical/print_coupon/README.md -->

## Dry the filament

Wet filament prints with bubbles and hairs, and the layers hold badly together. Dry it just before you print, and print from a dry box.

| Plastic | Temperature | Time |
|---|---|---|
| PET-CF | 90 to 100 °C | 12 h |
| TPU 95A | 65 °C | 6 h |
| PEBA 90A, only for the optional Soft Finger | 70 to 75 °C | 6 to 8 h |

Many filament dryers stop at 70 °C. For PET-CF use an oven with moving air and check its real temperature first. Do not dry in an oven that you use for food.

<!-- source: mechanical/cadkit/PRINTING.md. The two sentences about dryer and oven are general practice, no source in the project -->

## Printer and settings

For another printer load the [settings](print_settings/README.md) by hand: File, Import, Import configs.

- **An open printer needs an enclosure for PET-CF,** cold air bends the part. Take the kit of the printer maker or a real printer enclosure. **Never use cloth, foam or cardboard.** They can catch fire at the hot nozzle or bed.
- **TPU** goes in from the spool on the outside, not through a filament changer.

| | PET-CF, strong | PET-CF, light | TPU 95A | PEBA 90A |
|---|---|---|---|---|
| Used for | arms, fingers, all parts under load | covers and boxes | pads, caps, flaps, stops | Soft Finger |
| Nozzle | 280 °C | 280 °C | 225 °C | 240 °C |
| Bed | 85 °C | 85 °C | 45 °C | 70 °C |
| Fan | off, 30 % on bridges | the same | 50 to 100 % | 20 to 50 % |
| Layer height | 0.2 mm | 0.2 mm | 0.2 mm | 0.2 mm |
| Walls | 5 | 4 | 4 | 4 |
| Fill | 100 % | 40 %, gyroid | 100 % | 100 % |
| Speed outside, inside | 40, 60 mm/s | 40, 60 mm/s | 25, 30 mm/s | 25, 30 mm/s |

With a 0.6 mm nozzle take 0.3 mm layers and 4 walls. The strength of the hand is calculated for the strong print. With less fill or fewer walls these numbers no longer count.

<!-- source: mechanical/print_settings, mechanical/cadkit/PRINTING.md -->

## How a part lies on the bed

The files are already turned the right way. **Do not turn the parts.** A printed part is weak between its layers, it carries only half as much there. So the parts lie in the direction in which their load runs along the layers.

| Part | Lies on | Why |
|---|---|---|
| Front Shell, Back Shell | the flat outside | Layers run along the walls. The seats for rails or bearings come out flat and parallel |
| Arms of OLGA Link | the side | The pull runs along the arm. The pin holes lie, so they come out a little oval: drill them |
| Hard Finger | the flat side | The finger bends along its layers |
| Pads | the grip face | The rough bed gives the face its grip |
| Nose, Spring Plug, small parts | as in the file | No supports, inserts in full plastic |
| Body and Crown of OLGA Iris | the flat top | The seats of the bearings come out flat and parallel |
| Arm and Sector of OLGA Iris | the flat top, the round neck looks up | The arm bends along its layers, and the teeth push along them |

Only the Cam Trial of OLGA Link, a bench tool, needs supports.

**The shells and the Body of OLGA Iris are the hard ones.** They have the longest first layer, and PET-CF pulls the corners up when it cools. Clean the plate with alcohol while it is cold, use a brim, and let the part cool on the bed before you take it off.

<!-- source: 16 and 8 MPa: mechanical/cadkit/PRINTING.md. Directions: "up" in print/parts.csv of each hand -->

## Shrinkage

PET-CF shrinks little on the outside, but its holes come out small. Measure one shell between two far holes. When it is more than 0.3 mm short over 100 mm, scale the part in the slicer.

- **Both shells of one hand, and Body and Crown of OLGA Iris:** one printer, one spool. Both arms of one side of OLGA Link: one job. Then they shrink the same way.
- **Shells of OLGA Rail:** the Length Bar tells you the scale before you print them.
- **Do not bake the finished parts.** Heat bends PET-CF, and the seats for bearings and inserts move.

<!-- source: Polymaker data for its PET-CF at 30 % fill: a 40 mm part measured 39.94 mm, a 10 mm hole 9.80 mm. 0.3 mm in 100 mm: our own limit -->

## Inserts and glue

> [!WARNING]
> **Gloves for the glue, no gloves at the drill.** Epoxy and Loctite can cause an allergy that stays. Wear nitrile gloves and open the window. Wipe glue off your skin with soap, never with alcohol. Take the gloves off before you use a drill, a turning drill can catch them.

An insert is a brass thread. You melt it into the plastic with a soldering iron.

1. Iron at 240 °C. Lay a shell of OLGA Rail with its outside on a thick cold metal plate.
2. Put the insert on the hole, the iron on the insert, and let the weight of the iron do the work.
3. Stop 0.2 mm before it is flush, then press it home with a cold flat bar. In OLGA Iris they sit deeper, see [step 1](iris/BUILD.md#step-1-everything-that-melts-or-needs-glue).
4. Screw a screw in by hand. It must stand straight.

The hole in the part is 4.0 mm for the M3 insert, which is 4.3 mm long (McMaster 94459A130). The long M4 insert of OLGA Iris needs a hole of 5.6 mm, it is 8.2 mm long (McMaster 94459A170).

**Glue:** rough the face with sandpaper, clean it with alcohol, use slow two-part epoxy. Wait 24 hours before you move the part and 72 hours before full load. Super glue is only for the rubber strips and stops and the soft caps: it breaks under shock.

<!-- source: inserts: mechanical/common/README_fasteners.md. Glue times: mechanical/link/steps.json -->

## Typical faults

| What you see | Why | What to do |
|---|---|---|
| Corners of a shell lift from the bed | Cold air, dirty plate | Clean the cold plate, bigger brim, print in an [enclosure](#printer-and-settings), never under cloth or cardboard. A bent shell is scrap: its bearings or rails no longer stand in line |
| Hairs, bubbles, a rough face | Wet filament | Dry it again |
| Layers come apart | Too cold, too much fan, wet | 280 °C, fan off, dry the filament |
| Holes get smaller from part to part | The nozzle wears out | New hardened nozzle, print the coupon again |
| The nozzle is blocked | Fibers in a small nozzle | Clean it hot. When it happens often, use 0.6 mm |
| The pad does not click in | Pad or groove too big | Try the pad in another finger, then correct the printer |
| TPU jams in the feeder | Too fast, or it runs through a filament changer | Slower, feed it from the outside spool |
| A thin wall has a gap | Wall thinner than two lines | Look at this place in the slicer, use the 0.4 nozzle |

You changed the CAD? [PRINTING.md](cadkit/PRINTING.md) says how to make the plate files again.
