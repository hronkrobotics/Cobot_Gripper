# Print the parts

The body, the arms and the fingers of both hands are printed. This page says with which printer, which plastic and which settings, and in which order.

> **Status: designed, not built, not tested.** Times and grams come from the slicer, the program that cuts a part into layers. Nobody has printed and measured the parts yet.

| | OLGA Link | OLGA Rail |
|---|---|---|
| Printed pieces | <!--=link.printed_pieces-->27<!--/--> | <!--=rail.printed_pieces-->19<!--/--> |
| Time, all plates one after the other | <!--=link.print_h-->34<!--/--> h | <!--=rail.print_h-->?<!--/--> h |
| PET-CF | <!--=link.print_petcf_g-->496<!--/--> g | <!--=rail.print_petcf_g-->?<!--/--> g |
| TPU | <!--=link.print_tpu_g-->11<!--/--> g | <!--=rail.print_tpu_g-->?<!--/--> g |

**Settings:** [print_settings](print_settings/README.md) · **Test print:** [print_coupon](print_coupon/README.md) · **Optional parts:** [options](options/README.md) · **The script behind it:** [PRINTING.md](cadkit/PRINTING.md)

## What to print first

Do not start with the big shells. Small prints show the faults of the printer for a few grams.

1. **Test coupon** of your hand, about an hour. It tells you if your holes come out small, and you practice inserts and glue on it.
2. **One Hard Finger 62 and one TPU Pad 62.** Click the pad in and pull on it. This tests both plastics.
3. **Bench tools** of your hand. They are listed on the build pages of [OLGA Link](link/BUILD.md#print-these-bench-tools-first) and [OLGA Rail](rail/BUILD.md#print-these-bench-tools-first).
4. **The other small parts.**
5. **The shells last.** Measure the bearings and rails you really got before that.

## Material

| Plastic | For | Why this one |
|---|---|---|
| **PET-CF**, polyester with short carbon fibers | body, arms, hard fingers, bench tools | stiff, takes the heat of the motor, does not swell much in damp air |
| **TPU 95A**, hard rubber | pads, caps, flaps, stops | grips well and does not wear off quickly |
| **PEBA 90A**, softer rubber | only the optional Soft Finger 62 | springs back faster than TPU |

Carbon fiber wears a brass nozzle out in a few prints. It makes the holes wrong before you see it. Use a **hardened steel nozzle**, 0.4 mm. A 0.6 mm nozzle also works for the big parts and is faster.

Buy a second spool of PET-CF. One failed shell is enough to run out in the middle of a print. Amounts and prices: [parts list](../bom/README.md#printed-parts-and-filament).

ASA-GF, a plastic with glass fibers, is a second choice for the body. It bends up at the corners more and smells, so it needs a closed printer and fresh air.

<!-- source: mechanical/cadkit/PRINTING.md, Printers and materials -->

## Dry the filament

Wet filament prints with bubbles and hairs, and the layers hold badly together. Dry it just before you print, and print from a dry box.

| Plastic | Temperature | Time |
|---|---|---|
| PET-CF | 90 to 100 °C | 12 h |
| TPU 95A | 65 °C | 6 h |
| PEBA 90A | 70 to 75 °C | 6 to 8 h |

Many filament dryers stop at 70 °C. For PET-CF use an oven with moving air and check its real temperature first. Do not dry in an oven that you use for food.

<!-- source: mechanical/cadkit/PRINTING.md. The two sentences about dryer and oven are general practice, no source in the project -->

## Printer and settings

We plan for four Flashforge Adventurer 5M and one Bambu Lab A1. Any other printer with 220 x 220 mm of bed, a hardened nozzle and 280 °C can print the PET-CF parts.

> **Stay near a running printer.** One plate runs for many hours. Put a smoke alarm in the room, and keep paper and cloth away from the printer.

- **Adventurer 5M:** PET-CF. It is an open printer, and cold air bends the part. Close it with the enclosure kit of the printer maker or with a real printer enclosure. **Never use cloth, foam or cardboard.** They can catch fire at the hot nozzle or bed.
- **A1:** TPU and PEBA. Feed them from the spool on the outside, not through the AMS lite. No fiber filament here, its nozzle is too soft.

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

With the 0.6 mm nozzle take 0.3 mm layers and 4 walls. The strength of the hand is calculated for the strong print. With less fill or fewer walls these numbers no longer count.

**The easy way:** open a file from `print/plates/` of your hand in Flash Studio (Flashforge) or Bambu Studio (A1). All settings are inside. To load the settings by hand, use File, Import, Import configs, and pick the files from [print_settings](print_settings/README.md).

<!-- source: mechanical/print_settings, mechanical/cadkit/PRINTING.md -->

## How a part lies on the bed

A printed part is weak between its layers. There it carries only half as much as along the layers: 8 instead of 16 MPa in our calculations. So the parts lie in the direction in which their load runs **along** the layers. The STL files are already turned the right way. Do not turn them.

| Part | Lies on | Why |
|---|---|---|
| Front Shell, Back Shell | the flat outside | Layers run along the walls. The seats for rails or bearings come out flat and parallel |
| Arms of OLGA Link | the side | The pull runs along the arm. The pin holes lie, so they come out a little oval: drill them |
| Hard Finger | the flat side | The finger bends along its layers |
| Pads | the grip face | The rough bed gives the face its grip |
| Nose, Spring Plug, small parts | as in the file | No supports, inserts in full plastic |

No part of the hand needs supports. The Cam Trial of OLGA Link is a bench tool and does need them.

**The shells are the hard ones.** They have the longest first layer, and PET-CF pulls the corners up when it cools. Clean the plate with alcohol while it is cold, and let it dry. Use a brim, close the [enclosure](#printer-and-settings), and let the part cool on the bed before you take it off.

<!-- source: 16 and 8 MPa: mechanical/cadkit/PRINTING.md. Directions: "up" in mechanical/link/print/parts.csv and mechanical/rail/print/parts.csv -->

## Plates and times

These tables are written by a script. The printer column says how to share the work between four Adventurer 5M and one A1. With one printer, print the plates in the order of the table.

### OLGA Link

<!-- table link print_plates -->
| Plate | Printer | Parts | Nozzle | Material | Time | Grams |
|---|---|---|---|---|---|---|
| 1 | 5M no. 1 | 1 x Back Shell, 1 x Knuckle Seat, 1 x Spring Tube, 1 x Lever Cover Left | 0.4 | PET-CF | 7 h 23 | 113 |
| 2 | 5M no. 2 | 1 x Front Shell, 1 x Hard Finger 62, 1 x Spring Tube, 1 x Lever Cover Right, 1 x Centring Ring | 0.4 | PET-CF | 7 h 28 | 128 |
| 3 | 5M no. 3 | 1 x Outer Arm Right, 1 x Inner Arm Right, 1 x Rear Door, 1 x Knuckle Seat, 1 x Spring Post | 0.4 | PET-CF | 7 h 39 | 126 |
| 4 | 5M no. 4 | 1 x Outer Arm Left, 1 x Inner Arm Left, 1 x Hard Finger 62, 1 x Spring Post | 0.4 | PET-CF | 7 h 33 | 128 |
| 5 | A1 | 2 x TPU Pad 62, 1 x Rim Guard, 1 x USB Flap, 1 x Cable Grommet, 4 x Pin Cap | 0.4 | TPU 95A | 1 h 25 | 11 |

All plates together: 31 h 28, 506 g. With all printers running, everything takes about 7 h 54, with 15 minutes for heating and changing per plate.

<!-- /table -->

### OLGA Rail

<!-- table rail print_plates -->
| Plate | Printer | Parts | Nozzle | Material | Time | Grams |
|---|---|---|---|---|---|---|
| 1 | 5M no. 1 | 1 x Back Shell | 0.4 | PET-CF | 9 h 31 | 154 |
| 2 | 5M no. 2 | 1 x Front Shell | 0.4 | PET-CF | 9 h 20 | 152 |
| 3 | 5M no. 3 | 1 x Hard Finger 62, 1 x Nose, 1 x Centring Ring, 1 x Spring Plug | 0.4 | PET-CF | 2 h 30 | 44 |
| 4 | 5M no. 4 | 1 x Hard Finger 62, 1 x Nose, 3 x Spring Plug | 0.4 | PET-CF | 2 h 28 | 43 |
| 5 | A1 | 2 x TPU Pad 62, 1 x USB Flap, 1 x Cable Grommet, 2 x Stop Closed, 2 x Stop Open | 0.4 | TPU 95A | 1 h 14 | 9 |

All plates together: 25 h 03, 402 g. With all printers running, everything takes about 9 h 46, with 15 minutes for heating and changing per plate.

<!-- /table -->

Make the plates again after a change in the CAD, about 2 to 10 minutes for one hand:

    python mechanical/cadkit/printing.py link

The script looks for thin walls, steep slopes and long bridges. **FIX** means that the part does not print like this. **LOOK** means that you should look at this place in the slicer. The settings and the words are explained in [PRINTING.md](cadkit/PRINTING.md).

## Print the test coupon first

Every printer makes holes a little too small, and each one a different amount. In these hands 0.1 mm decides if a bearing fits. The coupon is one small print with pieces cut out of the real parts, in the same position on the print bed. If a piece fits, the real part should fit too.

There is one coupon for each hand, because the hands have different holes:

| | Coupon Link | Coupon Rail |
|---|---|---|
| Black plate, PET-CF | 1 h 04, 13 g | 49 min, 10 g |
| Orange plate, TPU, if you like | 15 min, 1 g | 15 min, 1 g |

![Test coupon of OLGA Link: small pieces of the real parts with numbers, and a row of rings for the bearing](print_coupon/coupon_link.jpg)

Print it with the same printer, nozzle, plastic and settings as the real parts. Let it cool. Then do three things:

1. **Find your number.** Try a bearing (Link) or a dowel pin (Rail) in a row of holes. The first hole that takes it tells you which **X-Y hole compensation** to type into the slicer, for example 0.05 when your holes are 0.1 mm too small. It takes two minutes.
2. **Try every piece.** Each number has a table line: what to put in, what is good, and what to do when it is too tight or too loose.
3. **Practice inserts and glue.** You melt in the first inserts and glue the first bearing here, where a mistake costs a few cents. After three days a bucket of 10 liters shows if the glue holds.

This correction does not help holes that lie on their side, like those in the arms. Drill them.

All steps, tables and a sheet for your results: **[print_coupon](print_coupon/README.md)**.

<!-- source: mechanical/print_coupon/README.md, link/print/PLATES.md and rail/print/PLATES.md in that folder -->

## Shrinkage

PET-CF shrinks little. A 40 mm part of one maker came out at 39.94 mm, but a 10 mm hole at 9.80 mm. So the outside sizes are nearly right and the holes are not. Measure one shell between two far holes. When it is more than 0.3 mm short over 100 mm, scale the part in the slicer. **The two shells of OLGA Rail need more care:** eight rail screws stand on a length of 140 mm there. Print the Length Bar first, one of the [bench tools of OLGA Rail](rail/BUILD.md#print-these-bench-tools-first), in the direction of the long side of the shells. It takes 22 minutes and is 140.0 mm long. Does it come out more than 0.25 mm short, scale both shells in the slicer by what is missing. Print both shells of one hand on one printer and from one spool, and both arms of one side of OLGA Link in one job, so that they shrink the same way. Turn one of the two fingers by 90 degrees on the plate: then a printer that is not quite square does not lean both fingertips to the same side.

Do not bake the finished parts. Heat makes PET-CF stronger, but it also bends it, and the seats for bearings and inserts move.

<!-- source: 39.94 and 9.80: data of Polymaker for its PET-CF at 30 % fill, collected in the material notes of the project. 0.3 mm in 100 mm: our own limit -->

## Inserts and glue

> **Gloves for the glue, no gloves at the drill.** Epoxy and Loctite can cause an allergy that stays. Wear nitrile gloves and open the window. Wipe glue off your skin with soap, never with alcohol. Take the gloves off before you use a drill, a turning drill can catch them.

An insert is a brass thread. You melt it into the plastic with a soldering iron.

1. Iron at 250 °C or less. For the shells of OLGA Rail 240 °C, with the outside of the shell on a thick cold metal plate.
2. Put the insert on the hole, the iron on the insert, and let the weight of the iron do the work.
3. Stop when it is flush or 0.1 mm deep. Press a cold flat bar on it for ten seconds.
4. Screw a screw in by hand. It must stand straight.

| Insert | Hole in the part | Length |
|---|---|---|
| M3 (McMaster 94459A130) | 4.0 mm | 4.3 mm |
| M5 (McMaster 94459A775) | 6.4 mm | 7.9 mm |

**Glue:** rough the face with sandpaper, clean it with alcohol, use slow two-part epoxy. Wait 24 hours before you move the part and 72 hours before full load. Super glue is only for the rubber strips: it breaks under shock.

<!-- source: inserts: bom/README.md, Screws, washers and inserts, and mechanical/common/README_fasteners.md. Glue times: mechanical/link/steps.json -->

## Typical faults

| What you see | Why | What to do |
|---|---|---|
| Corners of a shell lift from the bed | Cold air, dirty plate | Clean the cold plate, bigger brim, print in an [enclosure](#printer-and-settings), never under cloth or cardboard. A bent shell is scrap: its bearings or rails no longer stand in line |
| Hairs, bubbles, a rough face | Wet filament | Dry it again |
| Layers come apart | Too cold, too much fan, wet | 280 °C, fan off, dry the filament |
| Holes get smaller from part to part | The nozzle wears out | New hardened nozzle, print the coupon again |
| The nozzle is blocked | Fibers in a small nozzle | Clean it hot. When it happens often, use 0.6 mm |
| The pad does not click in | Pad or groove too big | Try the pad in another finger, then correct the printer |
| TPU jams in the feeder | Too fast, or it runs through the AMS lite | Slower, feed it from the outside spool |
| A thin wall has a gap | Wall thinner than two lines | Look at this place in the slicer, use the 0.4 nozzle |
