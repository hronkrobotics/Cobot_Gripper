# Start here

From nothing to the first grip, for one person. Read [SAFETY.md](SAFETY.md) before you touch a motor or a spring, it is one page.

> **Status: designed, not built, not tested.** You may be the first to build one. All times and forces are calculated or estimated, so go slowly and stop when something is not as described.

Most of the time you wait for parcels. Plan about ten to twelve weeks for OLGA Link and seven to nine for OLGA Rail, see the [plan](#the-plan).

## 1. Choose a hand

Bins: OLGA Link. Table: OLGA Rail. The reasons and the limits are in the [README](README.md#which-hand-for-which-job).
If both would do, we would build OLGA Rail first. Nearly everything in it is screwed. OLGA Link has many pins and bearings that you glue, and a cam that you try as a print first.

Then look at your robot: four M6 threads on a 50 mm circle, an 8-pin M8 plug at the wrist, 24 V. Which cable you need: [robot interfaces](subsystems/robot_interfaces.md).

## 2. Count what you have

You need a printer with a hardened nozzle, because carbon fiber wears brass out. You also need a soldering iron, a multimeter, hex keys and a bench supply with a current limit. All tools bought new cost about C$720, or C$585 without the supply. You probably have many of them already: [list of tools](bom/README.md#tools).

Buying every part costs C$<!--=link.cost_all_cad-->1,057<!--/--> for OLGA Link and C$<!--=rail.cost_all_cad-->1,210<!--/--> for OLGA Rail. With the motor, the small XIAO computer board and filament already there it is C$<!--=link.cost_owner_cad-->696<!--/--> and C$<!--=rail.cost_owner_cad-->849<!--/-->. The [workbook](bom/README.md#spreadsheet) works out your own sum.

<!-- source: tools: bom/README.md, Tools -->

## 3. Order the slow things

Read [Check these before you order](bom/README.md#check-these-before-you-order). Then order today:

- **The motor with its setup adapter.** It decides everything after it. Take V3.0 and KV75, the old version looks alike.
- **Bearings, shims, pins, rack and gear.** They come from far away, and only a few packs of the shims were left.
- **The bare board.** Five pieces are the smallest order, about US$3.50 with delivery. You can also use [perfboard](electrical/olga_board/BUILD_PERFBOARD.md).
- **Screws, springs and electronic parts.** Many come in packs of 25 or 100. Keep what is left over for a second hand. Wait with the M2.5 x 8 screws until you have measured the motor in step 5.

**Do not order the metal parts yet.** Only ask for one real quote now: [ORDER_METAL.md](mechanical/ORDER_METAL.md). Our C$<!--=link.metal_cad-->252<!--/--> for OLGA Link and C$<!--=rail.metal_cad-->286<!--/--> for OLGA Rail are guesses.

<!-- source: US$3.50: electrical/olga_board/jlcpcb/ORDER.md. Shims and M2.5 x 8: bom/README.md, Check these before you order, no. 7 and 3 -->

## 4. Print a coupon, a finger and a pad

Print the [test coupon](mechanical/print_coupon/README.md) of your hand first, about an hour. It shows how big holes really come out on your printer, and you practice inserts and glue on it. Then print one finger (about 2 h) and one pad (35 min). Click the pad in and pull on it.

When these fit, print the rest: about <!--=link.print_h-->34<!--/--> hours for OLGA Link, <!--=rail.print_h-->?<!--/--> hours for OLGA Rail. Measure the bearings and rails you really got before you print the big parts. Dry the filament and plan for a second spool. Settings and order: [PRINT.md](mechanical/PRINT.md).

<!-- source: coupon 1 h 04 and 49 min: mechanical/print_coupon/README.md. Finger and pad: mechanical/common/FINGERS.md, Printing. Second spool: bom/README.md, Printed parts and filament -->

## 5. The motor arrives: turn it by hand

These ten minutes tell you if the design can work. Nothing plugged in, multimeter on DC volts, on the two big contacts of the motor plug. Turn the output one turn in a second.

- **2.6 to 13.2 V:** good. A motor without power makes current, and the brake needs that. The meter also tells you which contact is plus. Mark it.
- **0 V:** stop. The brake cannot work, and an open hand would snap shut.

Then measure how deep the threads in the front ring are. They must be 4.8 mm or more. Now you can order the M2.5 x 8 screws. Details: [T01 and T02](tests/protocols/1_before_power.md).

<!-- source: tests/protocols/1_before_power.md, T01 A2 and T02 A1 -->

## 6. Order the metal parts, then measure them

Order only when the motor is measured and the prints fit. The parts take 3 to 6 days to make and 8 to 12 business days to arrive. Two pieces cost less each than one, so ask a friend.

- **OLGA Rail:** all metal parts in one order.
- **OLGA Link:** all but the cam disc. Try a printed cam first, because the real one is the most expensive part. Order it when the trial in step 10 runs freely.

When they arrive, measure every tight size on the drawing before you glue or screw anything: [ORDER_METAL.md](mechanical/ORDER_METAL.md).

<!-- source: times: bom/README.md, Cost by supplier. Trial cam: mechanical/link/steps.json, Cam on the motor -->

## 7. Build the board and test it

Solder it while you wait for the metal: [on the PCB](electrical/olga_board/BUILD_PCB.md) or [on perfboard](electrical/olga_board/BUILD_PERFBOARD.md). Load the [firmware](software/firmware_ak/README.md#1-flash-it) before the XIAO goes into its socket.

Then test it alone on the bench, as the build page says: tests 1, 3, 4 and 5. Test 2 needs the robot cable, tests 6 and 7 need the motor and the springs. They come later. Plan 2 hours. Go on only when every number is right.

<!-- source: 2 h: tests/README.md, T05 -->

## 8. Set up the motor

Do this once, with the PC tool of the maker and the setup adapter. Set the phase current limit to 2.3 A, the bus current limit to 1.5 A and the feedback to 500 Hz. These limits protect the hand if the firmware makes a mistake.

The next part needs the lead between motor and board. You make it in the building guide: step 2 for OLGA Link, step 5 for OLGA Rail. Make it now. Then:

1. Measure in the free plug of the lead which contact is plus, before you plug the motor in. This is test 6 of the [board page](electrical/olga_board/README.md#first-power-on-in-safe-steps). Then switch the 24 V off, wait 10 seconds, and only then plug the lead into the motor.
2. Let the board only listen, and check which way the angle grows. A wrong direction makes the hand push the wrong way. These are parts A and B of the [first start](software/firmware_ak/README.md#2-first-start-in-safe-steps). Stop after part B: part C is step 10 of this page, parts D to F are step 11.

<!-- source: leads: mechanical/link/steps.json and mechanical/rail/steps.json, "Make the two leads" -->

## 9. Build the hand

Follow the pictures: [OLGA Link](mechanical/link/BUILD.md) in <!--=link.steps-->15<!--/--> steps, about <!--=link.build_h-->10<!--/--> hours of work. [OLGA Rail](mechanical/rail/BUILD.md) in <!--=rail.steps-->15<!--/--> steps, about <!--=rail.build_h-->11<!--/--> hours.

The glue needs longer than you do. Epoxy wants 24 hours, and 72 hours before full load. The strong metal glue (Loctite 638) wants 24 hours, without activator. Glue early, then do something else.

**Do not build straight from the first step to the last.** The first run without springs and the brake test come in between, that is steps 10 and 11 of this page. Each guide says at which step to stop. The hand goes on the robot only after that.

<!-- source: glue times: mechanical/link/steps.json and mechanical/rail/steps.json -->

## 10. First run without springs

Put the hand together without springs. In OLGA Link the board is in its place already (step 11), in OLGA Rail it lies beside the hand (step 6). Move the hand by hand from closed to open and back: no rubbing, no hard spot. Then let the motor move it slowly, with the supply limited to 1 A: type `trial rail` or `trial link`. Start with the hand about half open. It pushes with 0.3 N m at most, closes first, then opens, and says `good` or `NOT GOOD`. If it opens first, type `off`: the direction of the motor is wrong ([first start](software/firmware_ak/README.md#2-first-start-in-safe-steps), part C).

Without springs you feel every fault. With springs you do not, and the hand can hurt you. OLGA Link does this run with the printed cam, and once more with the metal one.

<!-- source: 0.3 N m: mechanical/link/steps.json, Cam on the motor -->

## 11. Brake test, then the springs

Put in weak springs only: the thin spring of each side in OLGA Rail, the spring of one side in OLGA Link. Glasses on, foam below. Before you open the hand for the first time, plug the tested board into the motor lead. Connect the board to nothing else. Pull the hand open with two loops of string. A second person puts the stick between the pads with pliers. Alone, tie one loop to a fixed hook. Never put fingers between the arms or jaws. The stick then holds the hand open, without power. Pull the stick out with a string from 2 m away: [T06](tests/protocols/2_brake_and_size.md).

It must creep shut, from 100 mm in about 1.1 s (OLGA Rail) or 0.7 s (OLGA Link). Do not home the hand yet, that fails with weak springs. If it snaps, even once, take the springs out and find the reason. If it creeps five times out of five, put all springs in. Then home the hand, which means that it learns both ends of its way, do the first slow moves, and repeat the test with all springs: first pull the robot cable off the supply, then switch the supply off. Plan half a day.

## 12. Put it on the robot

Screw the robot plate to the flange. Measure the threads of the flange first, the screws go 6.3 mm in. Switch the tool power off and put the hand on with its four side screws. Leave the cable out. Switch the tool power on and check with the meter: +24 V on pin 5 and GND on pin 8 of the robot plug. Switch the tool power off again, wait 10 seconds, and only then plug the cable in.

Enter mass and tool point, and run at 10 % speed: [Dobot CR3](software/robot/dobot_cr3/README.md) or [Universal Robots](software/robot/ur/README.md). Set [the lowest force limit that your robot offers](SAFETY.md#on-the-robot). It can still be too much for the printed foot. So do the first bumps against foam, look at the foot after each one, and never stand under the hand.

<!-- source: 6.3 mm: mechanical/common/OLGA_SHARED.md -->

## 13. First pick

Put a soft block about 60 mm wide on foam on the table. Do not hold it in your hand. The arm stands still. Open to 100 mm, close with 20 N, look at the status. Then lift the block slowly, 50 mm high. Then switch the tool power off while it holds the block, with your hands away: the springs must keep it.

**Keep parts light.** After a power cut only the springs hold. They should keep a part of 0.3 to 0.9 kg at most, depending on hand, size and surface: [how heavy a part may be](SAFETY.md#how-heavy-a-part-may-be).

You have a gripper. Now measure it with the [test plan](tests/README.md). Nobody has real numbers yet, so yours will help everybody.

---

## The plan

| What | Order it | Waiting time | Smallest order |
| --- | --- | --- | --- |
| Motor and setup adapter | first day | 7 to 15 business days | 1 |
| Bearings, shims, motor plug | first day | 11 to 25 days | packs of 10 and 50 |
| Pins for OLGA Link, rack and gear for OLGA Rail | first day | 3 to 6 days to make, 8 to 12 business days to send | 1, but ten pins cost less than four |
| Bare board | first day | 2 days to make, 8 to 12 business days to send | 5 |
| Screws, springs, rails, electronic parts, filament | first day | not known, look at the shop | many in packs |
| Metal parts | after step 5 | 3 to 6 days to make, 8 to 12 business days to send | 1, two are cheaper each |
| Metal cam, OLGA Link only | after step 10 | the same once more | 1 |

<!-- source: bom/README.md, Cost by supplier and the tables of parts. 11 to 25 days: the shop showed 5 to 19 January 2027 on 25 December 2026 -->

| Week | OLGA Rail | OLGA Link |
| --- | --- | --- |
| 1 to 3 | Order, print, solder the board | the same |
| 3 to 4 | Motor arrives, turn it, order metal | the same, without the cam |
| 5 to 7 | Board test, motor setup, metal arrives | the same, then the trial with the printed cam |
| 7 to 9 | Glue, build, brake test, robot | Metal cam on its way, glue the arms |
| 10 to 12 | | Build, brake test, robot |

<!-- source: our own sum of the waiting times above plus one week for the strong glue. An estimate -->

This is the sum of the waiting times plus the glue, an estimate. Customs and holidays are not in it.

## Stop here if

- the motor shows 0 V when you turn it by hand,
- you are not sure which motor contact is plus,
- the threads in the motor ring are less than 4.8 mm deep, or those in the robot flange less than 6.8 mm,
- one number in the board test is wrong,
- something rubs or jams in the run without springs,
- the hand snaps shut in the brake test, even once,
- `status` shows a brake current while the hand stands still: switch the 24 V off at once,
- the plastic next to the motor gets warmer than 60 °C,
- the board is dark and the hand is warm: switch the 24 V off, pull the robot plug, and do not look for the fault with the power on.

Do not go on and do not turn a limit up. Find the reason first. If you cannot find it, open an issue on GitHub with a photo and your numbers.

<!-- source: tests/protocols/1_before_power.md T01 A2, A4 and T02 A1, software/firmware_ak/README.md part 2, mechanical/rail/motion.json heat -->
