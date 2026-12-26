# OLGA board

> **Designed, not built, not tested.** Voltages, currents and times on this page are calculated or come from datasheets. Numbers marked "estimated" are neither.

One flat controller board for both grippers, OLGA Link and OLGA Rail. It feeds the motor, talks to the robot and brakes the motor when the power goes away. You solder it yourself: all parts have legs.

**Build it:** [as a PCB](BUILD_PCB.md) (easier) · [on a perfboard](BUILD_PERFBOARD.md) (no board to order)

[Schematic](docs/schematic.png) · [3D model](3d/README.md) · [Order the bare board](jlcpcb/ORDER.md) · [Firmware](../../software/firmware_ak/README.md) · [Parts list](../../bom/README.md#controller-board)

![The board from the parts side](docs/board_top.png)

| | |
|---|---|
| Size | 70 x 50 mm, up to 12 mm high |
| Robot side | 24 V, GND and RS485 (two data wires, A and B) |
| Motor side | 24 V and CAN (the data bus of the motor), for a CubeMars AK45-10 V3.0 KV75 with its driver inside |
| Processor | Seeed XIAO ESP32-S3 |
| Parts for one board | about US$43, without the bare board |

For a gripper with a stepper motor use the [stepper board](../stepper_board/README.md). This one has no stepper socket.

## What it does

```mermaid
flowchart LR
  R[Robot cable] -- 24 V --> T[Thermal fuse in the lead]
  T --> P[Plug J1, fuse and diode]
  P -- 24 V --> M[Motor plug J2]
  P -- 24 V --> C[5 V converter]
  C -- 5 V --> X[XIAO]
  R <-- RS485 --> S[RS485 chip]
  S <--> X
  X <--> K[CAN chip]
  K <-- CAN --> M
  M -- motor pushes back --> B[Brake]
```

Follow the 24 V from the robot plug: it goes through a fuse and a diode to the motor and to the 5 V converter. The XIAO sits between two data lines, RS485 to the robot and CAN to the motor. The brake hangs on the motor side and works without the XIAO.

* **Protection:** a fuse that resets itself, a diode against swapped supply wires and against current back into the robot, a clamp against voltage spikes. A one-time [thermal fuse](#the-thermal-fuse-in-the-robot-lead) in the robot lead cuts the 24 V when the brake resistor gets too hot.
* **Measuring:** the XIAO reads the robot voltage and the current in the brake.
* **One button and one LED.**
* **Four spare pads (J3)** for an angle sensor (AS5600) or a touch sensor. They stay empty for now.

## Plugs

J1 and J2 are JST XH and stand upright along the left edge, the plug comes from above. They have 4 and 6 pins, so no plug fits the wrong header. The square pad is pin 1. It is the pin closest to the lower edge on both, so **the motor plug counts from the bottom**. How to make the two plugs is on the build pages.

<!-- connectors -->
| Plug | Pin | Print | Hole | Net | Goes to |
|---|---|---|---|---|---|
| J1, robot, 4 pins | 1 (square pad) | 24V | A5 | 24V_IN | robot cable, M8 pin 5, gray wire |
|  | 2 | GND | A6 | GND | robot cable, M8 pin 8, **red** wire |
|  | 3 | A | A7 | A_BUS | robot cable, M8 pin 1, white wire |
|  | 4 | B | A8 | B_BUS | robot cable, M8 pin 2, brown wire |
| J2, motor, 6 pins | 1 (square pad) | CH | A10 | CANH | motor CAN H |
|  | 2 | CL | A11 | CANL | motor CAN L |
|  | 3 | GND | A12 | GND | motor minus, **measure first** |
|  | 4 | GND | A13 | GND | motor minus, **measure first** |
|  | 5 | 24V | A14 | 24V | motor plus, **measure first** |
|  | 6 | 24V | A15 | 24V | motor plus, **measure first** |
| J3, sensor, 4 pads | 1 (square pad) | 3V3 | R15 | 3V3 | AS5600 board VCC |
|  | 2 | SCL | S15 | SCL | AS5600 board SCL |
|  | 3 | SDA | T15 | SDA | AS5600 board SDA |
|  | 4 | GND | U15 | GND | AS5600 board GND and DIR |
<!-- /connectors -->

* **The red robot wire is GND, not plus.** The gray wire is +24 V. Another cable may use other colors, so go by the M8 pin numbers and measure.
* Cut back and insulate the other robot wires (green, yellow, pink, blue).
* **Motor plug: measure first.** CubeMars does not publish which contact is plus. On the maker's photo red (+24 V) is the pin far from the two CAN pins, but that is only a photo. Plus and minus swapped kills the motor. Test step 6 shows how to find out.
* Motor lead: 22 AWG, two wires side by side for 24 V and two for GND, CAN pair twisted. Length from the motor plug to the plug of the board: 100 mm for OLGA Link, 50 mm for OLGA Rail. A longer lead does not fit into the body.
* Sensor: the AS5600 board runs on 3.3 V. Its DIR pin goes to GND. The pull-ups (R4, R5) are on this board. Solder its wires into the pads of J3 and tie them down.
* Hold each cable with a tie on the gripper body, above the plugs. The contacts must not carry the pull.
* The wires leave both plugs straight upwards. Above the pins at least 15 mm are free, that is 5 mm above the plug: enough for one narrow bend of 22 AWG wire. Do not lay them over the middle of the board, the motor sits 13.1 mm above it. Only the two wires of the [thermal fuse](#the-thermal-fuse-in-the-robot-lead) have to go there, laid flat. Do not lead the wires of J1 down past pin 1 either: the rear door of OLGA Link stands there, 12.8 mm above the board.
* **When to plug in.** In both hands push J1 and J2 in while the board is still outside. A plug needs about 5 to 6 mm of lift (estimated), more than there is over J1 in the finished OLGA Rail.

## Jumpers

<!-- jumpers -->
| Jumper | Setting | When |
|---|---|---|
| JP1 | 1-2 (G6-H6) and 3-4 (G7-H7) | normal, A to A and B to B |
| JP1 | 1-3 (G6-G7) and 2-4 (H6-H7) | A and B swapped, for a port that has them the other way around |
| JP2 | off | normal, short cable to the robot |
| JP2 | on (J9-J8) | 120 ohm between RS485 A and B. Only when the gripper is the last device on a long bus |
| JP3 | on (J6-J5) | normal, 120 ohm between CAN H and CAN L |
| JP3 | off | when the motor already has about 60 ohm, see below |
<!-- /jumpers -->

Leave both JP1 shunts off until the polarity test below has passed. Then a wrong cable cannot reach the RS485 chip.

CAN end resistor: the maker does not say if the motor has its own. Measure between the two CAN pins of the motor, without power:

| Motor alone | JP3 | Motor and board together |
|---|---|---|
| open | on | 120 ohm. Works with a short lead, but note it |
| about 120 ohm | on | 60 ohm, right |
| about 60 ohm | off | 60 ohm, right. With JP3 on it would be 40 ohm |

## How the brake works

**What you must know:**

* The springs always pull the hand closed. When the robot switches its 24 V off, and every emergency stop on a UR does that, the board brakes the motor and the hand closes slowly, in about a second.
* **The brake does not help while 24 V is on.** If only the motor driver fails, an open hand snaps shut in about 0.2 s and nothing stops it. Keep your hands away from an open powered hand.
* The board is not a safety device. Before you work near the gripper, make your own [risk assessment](../../SAFETY.md).

**How it works.** When the springs push the jaws shut, the motor turns as a generator. The transistor Q1 compares two voltages: the 24 V of the motor, and the robot voltage in front of the diode D1. As long as the robot feeds the motor, the motor side is lower and Q1 is off. When the motor pushes back, its side rises above the robot side by 2 to 4 V (the threshold of Q1) and Q1 turns the current into heat. R1 and R2 pull the robot side to zero when the robot is off or its cable is out. So the brake needs no processor and no robot power.

**What the brake does not stop.** If the robot power stays on and only the motor stops holding (a fault in the motor driver, a lost CAN lead, a crashed program), Q1 waits until the motor side is above 24 V. Then the jaws snap shut in about 0.2 to 0.25 s, with about 0.3 m/s per jaw at the end (calculated). Q1 survives it (about 4 J). So the firmware must not simply switch the motor off with open jaws.

**When Q1 breaks.** Shorted: the 24 V sit on R11, the board goes dark and RS485 is silent. R11 gets very hot, because 1.3 to 2.6 A put 2 to 7 W into a 1 W resistor. The diode D1 and the fuse F1 get warm too. The jaws still close slowly. F1 trips only when the robot can give more than about 2.7 A. It cools when the power goes off, and at the next power-on the heating starts again. The [thermal fuse](#the-thermal-fuse-in-the-robot-lead) on R11 should end this for good. Do not wait for it: switch the tool power off. Open: nothing shows in normal use, but the brake is gone and the jaws snap at the next power cut (about 0.33 m/s per finger on the Rail and 0.42 m/s on the Link, only D2 holds). Test step 5 finds an open Q1. Repeat it when something hit the board.

**What nobody has measured yet:**

* That the motor really feeds its own supply plug through its driver when it is dead. The whole calculation rests on this. Step 7 finds out.
* The real threshold and heat of Q1.
* How fast the voltage in front of D1 falls when the robot switches off with the plug in.
* The highest supply voltage of the AK45-10. It is not published. Another study in this project uses 28 V. Without the brake group the board can reach 30 V, or 32.5 V with a D2 at the end of its tolerance.
* Plus and minus of the motor plug, the CAN end resistor in the motor, and the size of its input capacitor.

<details>
<summary>The numbers behind the brake</summary>

Calculated with `design/brake_sim.py`, springs of 60 N per jaw open and 25 N closed, 70 mm travel. That is a little above the strongest choice in the project notes (58 N):

| Power cut with open jaws | Time to close | Speed at the end | Highest voltage |
|---|---|---|---|
| no brake | 0.13 s | 969 mm/s | 101 V |
| clamp diode D2 only | 0.24 s | 307 mm/s | 30.6 V, up to 32.5 V with a D2 at the end of its tolerance |
| **this brake**, threshold 1.2 / 2.2 / 4.0 V | 1.61 / 1.32 / 1.00 s | 36 / 46 / 63 mm/s | 1.8 / 2.8 / 4.6 V |
| relay contact with 3.3 ohm | 1.44 s | 34 mm/s | 3.4 V |

A second, separate calculation with three motor phases and six diodes gives 49 to 69 mm/s and 0.9 to 1.2 s for thresholds of 2 to 4 V, and 78 mm/s in its worst case (warm motor, weak transistor, no friction).
A third one takes the real springs and drives of both hands from `mechanical/link/motion.json` and `mechanical/rail/motion.json`. With thresholds of 2 to 4 V a finger ends with 45 to 66 mm/s after 1.3 to 0.9 s on OLGA Rail, and with 65 to 90 mm/s after 0.8 to 0.6 s on OLGA Link. The other pages of the project give one time, <!--=rail.shut_time_s-->1.22<!--/--> s (Rail) and <!--=link.shut_time_s-->0.73<!--/--> s (Link, from 130 mm): that is a second calculation (`tests/expected_calc.py`) for a transistor in the middle, 3 V, while this page shows the spread of the transistor.

**No external brake resistor is needed.** One close puts 1 to 3.5 J into Q1, and that warms its metal by about 4 K. R11 takes less than 1 J. A bigger resistor on the motor plate would only move this heat. It would not make the jaws slower, because the threshold of Q1 sets the speed. It would also not help when the 24 V stay on. Keep its screw hole as a spare until test step 7 has passed.

**When the robot switches off and its plug stays in,** a capacitor inside the robot can hold the voltage in front of D1 for a while, because only R1 and R2 empty it. Q1 then waits for this voltage plus 3 V. If the motor lets go at 10 V (a guess), a finger ends with 53 mm/s for 10 uF in the robot and up to 150 mm/s for 1000 uF on the Rail, and with 74 to 200 mm/s on the Link. That is much slower than without a brake, but not a creep. Nobody publishes this capacitor, so step 7 has to show it.

| Fast close with the robot power on | Brake: highest voltage, heat in Q1 | Relay: highest voltage, heat in D2 |
|---|---|---|
| 0.40 s | 26.6 V, 3.7 J | 30.3 V, 3.8 J |
| 0.62 s | 26.5 V, 3.2 J | 30.2 V, 3.2 J |
| 1.35 s | 26.4 V, 1.7 J | 30.1 V, 1.7 J |

**Why the transistor and not a relay.** In the calculation both stop the snap equally well. But the relay is open while the robot power is on, so in normal use every fast close goes into the clamp diode D2 at 30 V. A small signal relay would also have to carry the motor current through 1 A contacts, and its coil makes heat all the time. The transistor covers both cases and has no moving part.

Q1 has no heat sink. 1 W on average is the most, that is one 0.62 s close every 3.5 seconds. Free in the air it gets about 60 K warmer than the air with 1 W (datasheet, 62.5 K/W). Lying in a closed body it is more: with a room of 40 °C the chip reaches 110 to 155 °C at 1 W and 80 to 110 °C at 0.5 W (estimated, its limit is 175 °C). So stay at 0.5 W in a warm room until the test has shown the real number.

**The first pulse.** In the moment the robot cable is pulled, C1 and the capacitor inside the motor empty through Q1 and R11: about 21 A for some tenths of a millisecond, 25 to 80 mJ (calculated, the motor's capacitor is a guess). That is 460 W, more than a 1 W film resistor may see (Vishay PR01: about 200 W for 0.1 ms, read from the curve in its datasheet). So R11 must be **wirewound**. Yageo tests this type with ten times its power for 5 seconds.

</details>

## The thermal fuse in the robot lead

**A one-time thermal fuse sits in the 24 V wire of the robot lead and lies on the resistor R11.** If Q1 breaks and heats R11, the fuse should get hot too, open and cut the 24 V for good. It is a loose part between two wires, so the board itself does not change. Nobody has tested it in this place yet.

| | |
|---|---|
| Part | SETfuse C2, list no. E105, one for each hand. The smallest pack is 5: keep one as a spare and open one on purpose, see below |
| Opens for good | at 109 to 113 °C, printed on it as 115 °C |
| Stays closed | up to 89 °C with 5 A. The maker promises that for one week, not for years |
| Can switch off | 7 A at 50 V DC, says its [data sheet](https://datasheet.lcsc.com/datasheet/pdf/0cfac66fa0bc4f025614ba451040ee05.pdf). This hand needs 24 V and less than 3 A |
| Size | ceramic body 11.5 mm long and 3.3 mm thick, about 15 to 16 mm long with the sealed ends, 3.8 mm thick there. Bare leads, 34 mm long, 0.8 mm thick |

```mermaid
flowchart LR
  G[Gray robot wire, 24 V] --> T[Thermal fuse on R11]
  T --> J[J1 pin 1]
  J --> F[F1 and D1]
  F --> M[Motor side, 24 V]
  M -- only when braking --> Q[Q1 and R11]
```

**The brake keeps working when the fuse is open.** For the board that is the same as a pulled robot plug: R1 and R2 pull the robot side to zero, and the motor feeds Q1 and R11 from the other side (from the circuit, not measured).

**Make the lead.** Too much heat opens the fuse while you solder, and you cannot see that. So keep to the lengths. The wire from the plug to the fuse is 40 mm long. The wire from the fuse to the gray wire is 80 mm long, because it has to come back from R11 to the plug first. A shorter one would pull at the fuse. You need long nose pliers, shrink sleeve, a rubber band and polyimide tape (Kapton, list no. E95).

1. Beep the new fuse. It must beep.
2. Cut both leads to 30 mm, measured from the end of the body.
3. Hold one lead with the pliers, right at the body. Bend the lead behind the pliers, never at the body: 3 mm stay straight.
4. Fold this lead back along the body. Now both leads point the same way. The fold stands out 4 mm at most.
5. Wrap body and folded lead with one layer of polyimide tape. Cover the fold, too. It carries 24 V, and no bare metal may show there.
6. Slide a shrink sleeve of 20 mm over the straight lead, up to the body. Do not shrink it yet.
7. Slide a shrink sleeve of 20 mm over the wire of plug pin 1 and push it far away from the bare end.
8. Grip the straight lead with the pliers between the sleeve and the place of the joint. A rubber band round the handles holds them shut. The pliers take the heat away.
9. Solder the lead to the wire, at the very end of the lead. Touch it for **3 seconds at most**, with the iron at 400 °C or less. That is the limit of the data sheet for 30 mm of lead.
10. Do not move it for 20 seconds.
11. Cut the wire of 80 mm from the rest of a crimped lead. Slide a shrink sleeve of 20 mm over it and solder it to the folded lead in the same way.
12. Pull the sleeves over the joints. No bare metal may show between tape and wire. Hold the body of the fuse between two fingers while you shrink them. Does it get too hot to hold, stop.
13. Beep from pin 1 of the plug to the free end of the long wire. No beep means that the fuse has opened: take a new one.
14. This free end goes to the gray robot wire.

**Lay it on R11.** Do this with the board still outside the hand, the power off, both plugs in, and the XIAO, U2 and U4 in their sockets.

1. Cut two strips of polyimide tape, 5 mm wide and 60 mm long.
2. Pull one strip halfway through the 2 mm gap under R11, sticky side up, beside rows 13 and 14. Tweezers help. The legs of Q1 are in the way further up.
3. Lay the fuse on top of R11, along it. The fold points to row 18, both leads point to row 1.
4. **Push the fuse toward row 1 until the fold does not reach the middle of the holes in row 18.** In OLGA Link the cam disc turns there, 2.5 mm inside the edge of the board. A fold that sticks out further rubs on it, and the fold carries 24 V. The other end of the fuse now stands over the gap between U4 and the XIAO. That is right, about 7 mm of the fuse still lie on R11.
5. Pull both ends of the strip up, over the fuse and down on the other side. Press them on. Do the same with the second strip. The fuse must touch R11 and must not slide.
6. Use no nylon tie and no shrink sleeve at R11. R11 can get hotter than they stand.
7. Lead both wires to the left over U4, side by side, then over the pins of JP1 to the plug J1. Keep them flat and away from Q1.
8. Look along row 18 from the side. The fold still does not reach the middle of the holes.

There is room for this in both hands, but it is tight. In the 3D model the cam disc of OLGA Link passes 1.0 mm beside the fold, and the rear door stands 1.1 mm beside the wire at J1. In OLGA Rail the wires pass 1.0 mm below the motor, so nothing may stand higher than 12 mm above the board. The model was made for the SETfuse C2 only.

**Open one on purpose, before you trust it.** You need a second fuse and a second R11 (list no. E33). Work on a ceramic tile, away from everything that burns, with the window open and glasses on. Bind the fuse to the resistor with the tape as above, also shifted by the same amount. Connect both in series to the bench supply. Set the voltage to 24 V and the current limit to 2 A, then switch on. That puts 4 W into R11. The fuse must open, the current goes to zero and stays there, also when all is cold. Write down the time. Nobody knows it yet. Let everything cool for 10 minutes before you touch it. Not open after 2 minutes: switch off and do not count on the fuse. Bind it tighter and try again.

**What it does not do:**

* It does not notice a Q1 that only leaks. Then Q1 takes most of the heat and R11 stays cooler. The board still runs in this case and reports fault 12, detail 15. Switch the 24 V off at once.
* It may stay closed on a weak tool port. 0.6 A puts only 0.4 W into R11, less than its rating.
* It can open without a fault when it gets too warm in normal work. Q1 stands close to it and may reach 100 °C. Then the hand creeps shut, as with a pulled plug. Test step 7 checks the temperature.
* It does not protect the port of the robot, and it does not help against the [snap with 24 V on](#known-limits-and-the-next-board-version).

**When it has opened:** the board is dark and RS485 is silent, but the robot still gives 24 V. Switch off. The hand must be closed before you take the board out, because without the board it has no brake. Replace Q1, R11 and the fuse, and find out why Q1 broke. Never bridge the fuse. Then do test steps 1 to 5 again, and stage 2 of the brake test [T06](../../tests/protocols/2_brake_and_size.md#t06-closing-without-power) before the first use.

**Other parts.** The Cantherm SDF DF119S from DigiKey opens at 114 to 119 °C and is easier to get. Its data sheet gives only an AC rating, 10 A at 250 V, and says nothing about DC. Its metal case is connected to one lead, so 24 V sit on it: wrap it in two layers of tape and connect the lead on the side of the metal case to the plug. A resistor that works as a fuse does not do the job here: such a 1 W type (Yageo FKN) opens within 60 seconds at 36 times its power, and this fault gives only 2 to 7 W.

## Known limits and the next board version

* **An open hand can snap shut while the 24 V are on.** It takes about 0.2 to 0.3 s. A restart of the board, a broken CAN wire or a fault in the motor driver can cause it. Nothing on this board stops it. Keep your hands out of an open hand that has power.
* **Planned for the next version:** a switch in the 24 V line, in front of the point that Q1 watches. A steady pulse of the XIAO on the free pin D3 keeps it on. When the XIAO or the CAN bus goes silent, the pulse stops, the switch opens, and the brake works as if the robot plug were pulled. The XIAO gets its supply from in front of the switch, so it stays awake. It will be designed after the bench test [T02, line A1](../../tests/protocols/1_before_power.md#t02-motor-alone) has shown that a dead motor feeds its own plug. Without that the switch would be useless.
* **A dead brake does not show in normal use.** When Q1 is open, the hand works as always and snaps at the next power cut. So stage 2 of the brake test [T06](../../tests/protocols/2_brake_and_size.md#t06-closing-without-power) belongs to the regular service, every 10,000 cycles. Do it also before the first use after every repair and after a hard knock.
* **The thermal fuse works once and only for R11.** See [what it does not do](#the-thermal-fuse-in-the-robot-lead).

## First power-on, in safe steps

**Flash the XIAO first**, on the desk, before it goes into the board: see [Flash it](../../software/firmware_ak/README.md#1-flash-it). Later you can also flash it in the board, but then with J1 unplugged.

XIAO, U2 and U4 out of their sockets. No shunts on JP1 and JP3. Motor and sensor unplugged. Do the steps in this order and stop when a number is wrong.

**Step 1, no power.** Meter on ohms, black probe on GND (J1 pin 2) if nothing else is written.

| Measure | Expect |
|---|---|
| J1 pin 1 (24V) to GND | 3 to 6 k. Never below 1 k |
| J2 pin 6 (24V) to GND | climbs while C1 charges, ends above 1 k |
| U1 socket 5V to GND, and 3V3 to GND | no short, above 1 k |
| U1 socket 3V3 to J2 pin 6 | no beep. A beep means 24 V would reach the logic |
| U1 socket D0 to GND, and D2 to GND | 10 k each |
| U1 socket D1 to GND | 430 to 500 ohm |
| U1 socket D4 to 3V3, and D5 to 3V3 | 4.7 k each |
| J2 pin 1 to pin 2 with a shunt on JP3 | 120 ohm. Take the shunt off again |
| Q1 middle leg to GND | about 1 ohm |
| each pin of U1, U2 and U4 to the pin next to it | no beep. Exceptions: U4 pins 2 and 3 |
| J3: each pad to J2 pin 6 | no beep |

**Step 2, the robot plug alone.** Plug not in the board. First without power: beep from pin 1 of this plug to the gray wire, or to pin 5 of the round plug. No beep means that the [thermal fuse](#the-thermal-fuse-in-the-robot-lead) is open. Then switch the 24 V on and measure in the plug, red probe on pin 1, black probe on pin 2.

| Measure | Expect |
|---|---|
| pin 1 to pin 2 | **23 to 26.5 V**. If it shows minus, stop: the two wires are swapped. If it shows 0 V, the thermal fuse is open or the robot gives no power. More than 28 V is too much for this board. Write the number down for step 3 |
| pin 3 to pin 2, and pin 4 to pin 2 | between 0 and 5 V. Never 24 V |

**Step 3, 24 V on the board, modules still out.** Switch off, plug in, switch on. Better with a bench supply: 24 V, 0.1 A limit.

| Measure to GND | Expect |
|---|---|
| J2 pins 5 and 6 | 0.1 to 0.4 V less than the number of step 2 |
| U3 pin 3, and U2 socket pin 3 | 4.9 to 5.1 V |
| U1 socket 5V | 4.6 to 5.0 V |
| U1 socket D1 | the number of step 2 divided by 11, 10 % more or less. 24 V gives 2.0 to 2.4 V |
| U1 socket D0 | 0.0 V. If it shows more and the supply sits in its current limit, Q1 is broken or turned around |
| all other pins of the U1 socket and all pads of J3 | 0 V. The XIAO makes the 3.3 V, and it is not in yet |
| Q1 | stays cold |

**Step 4, one module at a time.** Always switch off, wait 10 seconds, plug in, switch on.

1. XIAO in. 3V3 reads 3.2 to 3.4 V.
2. U4 in. Pin 8 reads 3.3 V, pin 3 reads below 0.4 V.
3. U2 in, shunt on JP3. Pin 3 reads 5 V, pin 5 reads 3.3 V, pin 8 reads 0 V. J2 pins 1 and 2 read about 2.5 V each.
4. Both JP1 shunts on.

**Step 5, the brake, without a motor.** Robot plug out, motor unplugged. Connect a bench supply to the motor header, plus to J2 pin 6 and minus to J2 pin 3. The easy way: plug the board end of the motor lead into J2 and clip the supply to its free end. Set **0.3 A** first, start at 0 V and turn the voltage up slowly to 8 V at most. It takes a few seconds, not minutes.

| Watch | Expect |
|---|---|
| supply | goes into its current limit somewhere between 2 and 5 V and stays there |
| U1 socket D0 to GND | about 0.3 V |
| Q1 | gets warm (about 1 W) |

If the supply reaches 8 V without current, the brake does not work: check Q1, R9 and Z1.

**Step 6, the motor lead.** Plug only the board end of the lead into J2. The motor end stays free. Switch 24 V on and measure in the free plug.

1. Find which contact of this lead carries plus. Then find plus on the motor itself: turn the bare motor by hand and measure at its plug, test [T02 A1](../../tests/protocols/1_before_power.md#t02-motor-alone) shows how. If the motor gives no voltage, compare with the markings on the motor and with the maker's drawing, or ask CubeMars. **Do not go by the wire colors alone, and do not plug in until you are sure.**
2. Check that the two CAN contacts show about 2.5 V and never 24 V.
3. Switch off, wait 10 seconds, set JP3 as in the table above, plug the motor in.
4. Feed the board from the bench supply instead of the robot, 24 V and 1 A limit, plus to J1 pin 1 and minus to J1 pin 2. First only listen, with the limit at 0.5 A, and check the direction. Then do the trial without springs, with the limit at 1 A. These are parts B and C of the [first start](../../software/firmware_ak/README.md#2-first-start-in-safe-steps).

**Step 7, the brake with springs.** This is test [T06](../../tests/protocols/2_brake_and_size.md#t06-closing-without-power), and you do it when the hand is built. Follow that page, it has the times to compare with. No hands near the fingers, safety glasses on. The fingers must creep shut every time, never snap. One snap is enough to stop.

1. Weak springs, no power at all. This comes before the first homing, because homing does not work with weak springs. The motor is plugged into the board, the robot cable is connected to nothing. A stick holds the fingers open, you pull it out with a string.
2. All springs. First home the hand and do the first slow moves ([T07](../../tests/protocols/2_brake_and_size.md#t07-first-run-size-and-mass), part A). Then the hand is open, then you pull the robot cable off the supply.
3. All springs. The cable stays in and the supply is switched off. This may be faster, see [How the brake works](#how-the-brake-works).

At the end close fast ten times in a row and measure the metal of Q1 with a thermometer: 100 °C is the most. Measure the body of the thermal fuse, too: 80 °C is the most (our own limit, 9 °C below the value of the maker). Is it warmer, close less often.

## USB

**Unplug the robot cable (J1) before you plug in USB.** The 5 V pin of the XIAO is wired straight to its USB socket. With both supplies on, the board pushes about 4.6 V into the computer.
USB alone is fine for flashing. The diode D3 keeps USB power out of the converter and the motor stays off. An ESP32-S3 that already has our firmware needs the text command `flash` before each upload: [Flash it](../../software/firmware_ak/README.md#1-flash-it).

## For the firmware

| Pin | Net | Note |
|---|---|---|
| D0 | brake current | an input, it only watches. 1 V per A. A fast close gives 0.3 to 0.6 V, a close of 1.35 s about 0.1 V or less. After a power cut the XIAO has no power, so there is nothing to read. A pulled cable or a sudden dip of the robot voltage gives a very short pulse up to the top of the range, so read it twice. A steady voltage while the motor rests means that Q1 leaks. A Q1 that is shorted fully takes the power of the XIAO away, so then the only sign is that RS485 is silent. 0 V in a 0.6 s close means that Q1 is open. With a leaking or shorted Q1 do not count on the fuses: F1 trips only above about 2.7 A, many robots limit their port below that, and the thermal fuse on R11 does not notice a leaking Q1. R11 or Q1 gets very hot, so send an error and switch the tool power off |
| D1 | robot voltage | divided by 11, like on the stepper board. It sits **in front of** the diode, so it drops at once when the robot power goes. 24 V reads 2.18 V |
| D2, D6, D7 | RS485 send, TX, RX | U4 lets RX float while it sends, so switch on the pull-up of RX |
| D4, D5 | SDA, SCL | 4.7 k pull-ups on the board |
| D8, D10 | CAN TX, CAN RX | the CAN chip has its own pull-up on TX, so there is no resistor for it on the board |
| D9 | button and LED | the button shorts this pin to GND, so the firmware may only pull it low or let it float |
| D3 | free | on the spare pad U14 |

`BRAKE_WATTS` in `software/firmware_ak` stays 0 until test step 7 has passed. Then it may go up to 1, or 0.5 in a warm room. `PIN_BRAKE` is D0. The brake works without it: the firmware only reads the current there and reports a fault when it does not end.

## Which parts for which gripper

| | Fit | Leave out |
|---|---|---|
| Gripper with strong closing springs: **both OLGA hands** | everything | nothing |
| Gripper without them | all other parts | the brake group **Q1, R9, R10, R11, Z1**. No wire or bridge is needed in its place |
| No angle sensor and no touch sensor (normal for now) | all other parts | R4, R5. J3 has no part |

<!-- count -->
31 soldered parts, 8 wires on top, 114 solder joints (16 of them wire ends). Without the brake group: 26 parts and 103 joints.
<!-- /count -->

## Size and height

Height above the top face of the board, highest first. The limit is 12.0 mm.

<!-- heights -->
| Part | Height, mm | Where the number comes from |
|---|---|---|
| U1 | 11.6 | socket 4.6 (Samtec) + plastic of the pin strip 2.5 + XIAO to the top of its USB shell 4.4 (maker's 3D model) |
| U3 | 10.2 | Traco drawing 10.1 |
| J1, J2 | 9.8 | with the plug in, JST drawing. The header alone is 7.0 |
| C1 | 9.0 | can 8 mm with sleeve, legs bent (estimated) |
| JP1, JP2, JP3 | 8.6 | pin strip with shunt, as on the stepper board |
| U2, U4 | 8.5 | chip in its socket, as on the stepper board |
| LED1 | 6.0 | standing on its flange (estimated) |
| R11 | 5.8 | 2 mm air + body up to 3.8 (Yageo) |
| C2, C3 | 5.7 | Vishay part, 2.5 mm legs |
| Q1 | 5.2 | body 4.6 to 4.7, plus air (estimated) |
| SW1 | 4.6 | Omron 4.3 to the top of the button |
| D1, D2 | 3.8 | body 3.6 |
| F1 | 3.6 | Littelfuse 3.0, plus air |
| D3 | 2.8 | body 2.7 |
| R1, R2, R4, R5, R6 | 2.6 | body 2.5 |
| Z1 | 2.1 | body 2.0 |
| R3, R7, R8, R9, R10 | 2.0 | body 1.9 |
| J3, TP1 | 0.5 | solder only |
| W1 to W8 | 1.6 | insulated 22 AWG wire (estimated) |
<!-- /heights -->

* **Below the board:** 2 mm with the legs cut, 1.9 mm for the legs that stay as they are. The limit is 3.0 mm.
* **USB:** the middle of the socket is 26.3 mm up the right edge and about 10 mm above the board. A USB plug is thicker than the socket and reaches about 13.2 mm, but outside the board edge and only while you flash.
* **Plugs and cables:** J1 and J2 stand at the left edge, from 3.4 to 9.2 mm inside it and from 11.2 to 41.3 mm above the lower edge. With the plug in they are 9.8 mm high, and the wires go straight up from there. No plug, wire or part looks over any edge.
* **Room in the hands:** the least air is 1.3 mm, above the XIAO, where a cable tie of OLGA Link sits. The test in `check.py` asks for 0.8 mm. Sideways the closest part is Q1, about 0.9 mm from the cam disc of OLGA Link. It is only as good as the CAD files of 2026-12-25: if the hands change, run `mechanical/common/board_room.py`, copy `room.csv` here and run the check again.
* **Corners and side edges:** no part within 4 mm of an M2 hole, nothing that stands on the board closer than 3.4 mm to the left or right edge. So the board can slide in between ledges and rails. The USB socket ends about 1.3 mm inside the edge, 7 mm above the board. No solder joint sits closer than 4.7 mm to the left and right edge.
* **Button** at 57.9 / 11.0 mm and **LED** at 55.3 / 6.0 mm, measured from the lower left corner. The bodies of 2026-12-25 have no opening for them.
* **Screws:** four M2 on 66.0 x 46.4 mm, as on the stepper board.

## Design notes

Checked by calculation and by reading the files back, not by measurement.

* **Why R11 is not a fuse itself.** R11 already has a coating that does not burn (Yageo KNP, equal to UL 94 V-0). A fuse resistor of the same size (Yageo FKN) needs about 36 W to open within a minute. The thermal fuse opens by heat, so it also works with a weak supply.
* **Eight wire links.** The A and B swap block needs one crossing, the motor CAN lines cross the robot lines A and B, and three more wires feed 5 V, 3.3 V and CAN TX around the two chips. All can be printed as copper for no extra money on a PCB, see [ORDER.md](jlcpcb/ORDER.md).
* **Why the motor plug counts from CAN H to 24 V.** With 24 V at the upper end, the power parts stay together above the signal lines. The other order was tried too: the search for a layout stayed at 8 to 12 crossings, with this one it reached none.
* **Why J3 is only four pads.** An upright 5-pin plug was tried at the lower left, at the upper right and beside the XIAO. The search left at least 12 crossings each time, with four pads it reached none.
* **At boot:** the RS485 driver is off (R3) and the CAN chip is quiet (its own pull-up). The boot text of the ESP32 on TX does not reach the bus.
* **Highest supply voltage: 28 V.** D2 may start to conduct at 28.5 V. Short spikes are its job, but a steady 30 V would overheat it. The robots give 24 V.
* **Dips:** the logic keeps working down to about 7 V at the plug (the converter needs 6.5 V). A sudden dip to 18 V lets Q1 empty C1 down to about 21 V, some 6 to 20 mJ. That is harmless.
* **Fuse:** F1 holds 1.35 A at 20 °C and about 0.9 A at 60 °C (estimated). Once tripped it stays hot and open until the power goes off, then it closes again. So it cannot end a fault for good, the thermal fuse in the robot lead can. The motor takes 0.6 A steady and 2 A for 1 s. The fuse does not protect the port of the robot: a UR3e gives 0.6 A, and 2 A only for 1 s, and the plug of the CR3 is made for 1 A. The current limit in the firmware has to keep to that. As a second limit behind it, set the phase current of the motor to 2.3 A in the maker's PC tool.
* **Reversed supply:** D1 keeps it away from the motor and the converter, and Z1 protects Q1. About 5 mA would flow out of pin D1 of the XIAO, and the RS485 wires would sit far below the board's GND. That is why the modules and the JP1 shunts go in last.
* **24 V and logic:** no logic pad sits in the hole next to a 24 V pad.
* **Copper:** 1.5 mm for 24 V, GND and brake (3.2 A for a 10 °C rise), 0.8 mm for signals.

## Files

| Folder | What is in it |
|---|---|
| `design/board.py` | the single source: parts, hole positions, nets, tracks, wires |
| `design/make.py` | writes the KiCad, JLCPCB and `docs/` files below from `board.py` |
| `design/step_pictures.py` | draws the step pictures of the two build pages and fills their tables |
| `design/check.py` | reads the written files back and checks them. `--selftest` proves that it finds faults |
| `design/brake_sim.py` | the calculation behind the brake |
| `design/room.csv`, `design/room.png` | free height above the board in both hands, from the CAD files. x and y count from the middle of the board |
| `kicad/` | KiCad 8 project: schematic, board, own symbols and footprints |
| `jlcpcb/` | Gerber zip to upload, part list, positions, and [ORDER.md](jlcpcb/ORDER.md) with the options to pick |
| `docs/` | pictures and [wiring_table.csv](docs/wiring_table.csv) |

To change the board, edit `design/board.py`. Then run `make.py`, `check.py` and `step_pictures.py` in `design/`. You need Python 3.12 and `pip install numpy scipy shapely matplotlib gerbonara pillow`.

## Reference tables

`design/make.py` writes these tables from the layout. "Step 2" in the second table is step 2 of the build pages.

<details>
<summary>Parts, prices and second choices</summary>

<!-- parts -->
| Ref | Part | Maker part (DigiKey link) | Qty | USD each | Other source |
|---|---|---|---|---|---|
| U1 | Low socket strip 1 x 7, 4.6 mm high | [Samtec SLW-107-01-T-S](https://www.digikey.ca/en/products/detail/samtec-inc/SLW-107-01-T-S/1104829) | 2 | 0.97 | a normal 8.5 mm high socket also fits the holes, but the board is then 15.5 mm high |
| U2 | CAN transceiver with 3.3 V logic pin, DIP-8 | [Microchip MCP2562-E/P](https://www.digikey.ca/en/products/detail/microchip-technology/MCP2562-E-P/4079966) | 1 | 1.31 | MCP2562FD-E/P, 1.54 USD, same pins [link](https://www.digikey.ca/en/products/detail/microchip-technology/MCP2562FD-E-P/4842807) . Not the MCP2561 or MCP2551 |
| U3 | 24 V to 5 V converter, 1 A, SIP-3 | [Traco Power TSR 1-2450](https://www.digikey.ca/en/products/detail/traco-power/TSR-1-2450/9383780) | 1 | 6.28 | LCSC C22371890, YLPTEC R-78E5.0-1.0, same size and pins. The K7805-1000R3 from AliExpress is 17.5 mm tall and does not fit |
| U4 | RS485 transceiver, 3.3 V, DIP-8 | [Texas Instruments SN75HVD12P](https://www.digikey.ca/en/products/detail/texas-instruments/SN75HVD12P/522599) | 1 | 8.89 | LCSC C3231887, MAX3485EPA+, same pins. AliExpress, option MAX3485CPA [link](https://www.aliexpress.com/item/33025227461.html) |
| J1 | JST XH header, 4 pins, straight, plug from above | [JST B4B-XH-A](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/B4B-XH-A/1651047) | 1 | 0.17 | any JST XH 2.5 mm header with 4 straight pins. Not the side entry type S4B |
| J2 | JST XH header, 6 pins, straight, plug from above | [JST B6B-XH-A](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/B6B-XH-A/1000381) | 1 | 0.23 | any JST XH 2.5 mm header with 6 straight pins. Not the side entry type S6B |
| F1 | Resettable fuse, 30 V, holds 1.35 A at 20 °C | [Littelfuse RUEF135](https://www.digikey.ca/en/products/detail/littelfuse-inc/RUEF135/5016005) | 1 | 0.54 | any 30 V fuse for 1.1 to 1.35 A, 5 mm legs, disc up to 9 mm wide |
| D1 | Schottky diode 60 V 2 A, DO-15 | [Vishay SB260-E3/54](https://www.digikey.ca/en/products/detail/vishay-general-semiconductor-diodes-division/SB260-E3-54/2146198) | 1 | 0.79 | SB240 or SR240, 40 V 2 A in DO-15: AliExpress, option SR240 [link](https://www.aliexpress.com/item/4000208639579.html) |
| D2 | TVS diode, one-way, 25.6 V stand-off, DO-15 | [Littelfuse P6KE30A](https://www.digikey.ca/en/products/detail/littelfuse-inc/P6KE30A/285938) | 1 | 0.66 | another maker's P6KE30A, not P6KE30CA (two-way) |
| D3 | Schottky diode 40 V 1 A, DO-41 | [Taiwan Semiconductor 1N5819](https://www.digikey.ca/en/products/detail/taiwan-semiconductor-corporation/1N5819/7357079) | 1 | 0.32 | AliExpress, option 1N5819 [link](https://www.aliexpress.com/item/1005001552094086.html) |
| C1 | Electrolytic capacitor 100 uF 50 V, 8 x 11.5 mm, low ESR | [Panasonic EEU-FR1H101](https://www.digikey.ca/en/products/detail/panasonic-electronic-components/EEU-FR1H101/2433588) | 1 | 0.71 | any 100 uF 50 V low ESR type of 8 x 11.5 or 8 x 13 mm. Not a 10 mm can, it is too high |
| C2, C3 | Ceramic capacitor 100 nF 50 V X7R, 2.5 mm legs | [Vishay K104K15X7RF53L2](https://www.digikey.ca/en/products/detail/vishay-beyschlag-draloric-bc-components/K104K15X7RF53L2/2820506) | 2 | 0.27 | AliExpress, option 100NF [link](https://www.aliexpress.com/item/32973259342.html) |
| Q1 | P-channel MOSFET 60 V 27 A, TO-220 | [onsemi FQP27P06](https://www.digikey.ca/en/products/detail/onsemi/FQP27P06/965349) | 1 | 4.06 | SparkFun COM-10349, 1.75 USD in stock on sparkfun.com on 2026-12-25. IRF9Z34N also has the same legs |
| R11 | Resistor 1 ohm, 1 W, **wirewound**, 9 x 3.5 mm body | [Yageo KNP1WSJT-52-1R](https://www.digikey.ca/en/products/detail/yageo/KNP1WSJT-52-1R/9119596) | 1 | 0.19 | any **wirewound** 1 ohm 1 W axial with a body up to 9.5 x 3.8 mm. No film resistor: the first pulse of the brake is above its limit |
| Z1 | Zener diode 15 V 0.5 W, DO-35 | [onsemi 1N5245B](https://www.digikey.ca/en/products/detail/onsemi/1N5245B/977604) | 1 | 0.17 | BZX79C15 or BZX55C15, same size |
| R3, R9, R10 | Resistor 10 k, 1/8 W, 5 % | [Stackpole CF18JT10K0](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF18JT10K0/1741566) | 3 | 0.10 | any 1/8 W axial with a body up to 3.6 mm long |
| R1, R4, R5 | Resistor 4.7 k, 1/4 W, 5 % | [Stackpole CF14JT4K70](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF14JT4K70/1741428) | 3 | 0.10 | any 1/4 W axial, for example the AliExpress 600pcs set [link](https://www.aliexpress.com/item/1005006179281226.html) |
| R2 | Resistor 470 ohm, 1/4 W, 5 % | [Stackpole CF14JT470R](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF14JT470R/1741440) | 1 | 0.10 | any 1/4 W axial, for example the AliExpress 600pcs set [link](https://www.aliexpress.com/item/1005006179281226.html) |
| R6 | Resistor 1 k, 1/4 W, 5 % | [Stackpole CF14JT1K00](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF14JT1K00/1741314) | 1 | 0.10 | any 1/4 W axial, for example the AliExpress 600pcs set [link](https://www.aliexpress.com/item/1005006179281226.html) |
| R7, R8 | Resistor 120 ohm, 1/8 W, 5 % | [Stackpole CF18JT120R](https://www.digikey.ca/en/products/detail/stackpole-electronics-inc/CF18JT120R/1741576) | 2 | 0.10 | any 1/8 W axial with a body up to 3.6 mm long |
| SW1 | Push button 6 x 6 mm | [Omron B3F-1000](https://www.digikey.ca/en/products/detail/aratas-formerly-omron-components/B3F-1000/33150) | 1 | 0.35 | AliExpress, option 6x6x5mm [link](https://www.aliexpress.com/item/4001166999847.html) |
| LED1 | LED red 3 mm, 2 mA type | [Vishay TLLR4400](https://www.digikey.ca/en/products/detail/vishay-semiconductor-opto-division/TLLR4400/4074716) | 1 | 0.56 | any red, yellow or green 3 mm LED, not blue or white: AliExpress, option 3mm Box [link](https://www.aliexpress.com/item/1005005708510866.html) |
| | Seeed Studio XIAO ESP32-S3 (without camera board) | [113991114](https://www.digikey.ca/en/products/detail/seeed-technology-co-ltd/113991114/19285530) | 1 | 7.49 |  |
| | DIP-8 socket, 7.62 mm rows (for U2 and U4) | [1-2199298-2](https://www.digikey.ca/en/products/detail/te-connectivity-amp-connectors/1-2199298-2/5022039) | 2 | 0.27 | AliExpress, option 8 PIN [link](https://www.aliexpress.com/item/32917069084.html) |
| | Pin strip 1 x 40, for the jumpers and the XIAO | [PREC040SAAN-RC](https://www.digikey.ca/en/products/detail/sullins-connector-solutions/PREC040SAAN-RC/2774814) | 1 | 0.49 | AliExpress, option 1X20Pin (10PCS) [link](https://www.aliexpress.com/item/4000988113226.html) |
| | Shunt for jumpers (JP1 takes 2) | [QPC02SXGN-RC](https://www.digikey.ca/en/products/detail/sullins-connector-solutions/QPC02SXGN-RC/2618262) | 4 | 0.10 | AliExpress, option Shut up + Black [link](https://www.aliexpress.com/item/1005008466085991.html) |
| | JST XH housing, 4 pins, robot | [XHP-4](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/XHP-4/683353) | 1 | 0.10 |  |
| | JST XH housing, 6 pins, motor | [XHP-6](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/XHP-6/1651016) | 1 | 0.10 |  |
| | JST XH contact, pack of 100 (needs a crimp tool) | [SXH-001T-P0.6](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/SXH-001T-P0-6/26213115) | 1 | 4.71 | no tool needed: JST ASXHSXH22K305 leads, crimped at both ends, cut in half gives two each [link](https://www.digikey.ca/en/products/detail/jst-sales-america-inc/ASXHSXH22K305/6684932) |
| | **Total for one board without the bare board** | | | **about 43** | |
<!-- /parts -->

Not on the board, but needed in every hand: the [thermal fuse](#the-thermal-fuse-in-the-robot-lead) in the robot lead, [SETfuse C2](https://www.lcsc.com/product-detail/C3032538.html), 115 °C, US$0.13 each in a pack of 5 (LCSC, 2026-12-25). Second choice: [Cantherm SDF DF119S](https://www.digikey.ca/en/products/detail/cantherm/SDF-DF119S/1014761), US$0.87.

Every lead goes through a 1.1 mm hole. Do not swap D1 for an SB340 or 1N5822: their leads are 1.3 mm thick.

</details>

<details>
<summary>Places of all parts</summary>

Holes: letters A to X from left to right, numbers 1 to 18 from the bottom, seen from the parts side. `A1` is the lower left hole. A hole has the same name on both sides of the board.

<!-- places -->
| Ref | Value | First pin in hole | Other pins | Mind |
|---|---|---|---|---|
| U1 | XIAO ESP32-S3 | X13 | row to R13, second row R7 to X7 | low sockets for the XIAO, USB to the right. D0 is X13, 5V is X7 |
| U2 | MCP2562-E/P | P1 | P2 P3 P4 M4 M3 M2 M1 | notch looks to row 1 |
| U3 | TSR 1-2450 | F12 | F11 F10 | marked face looks to column A, pin 1 = input |
| U4 | SN75HVD12P | P6 | P7 P8 P9 M9 M8 M7 M6 | notch looks to row 1 |
| J1 | JST XH 4 upright | A5 | A6 A7 A8 | stands upright, the side with the two slots looks to column A |
| J2 | JST XH 6 upright | A10 | A11 A12 A13 A14 A15 | stands upright, the side with the two slots looks to column A |
| J3 | 4 wire pads | R15 | S15 T15 U15 | no part, pads for sensor wires |
| F1 | RUEF135 | C1 | C3 | lies flat, body to column X |
| D1 | SB260 | A17 | F17 | band at the first hole |
| D2 | P6KE30A | D15 | D11 | band at the first hole |
| D3 | 1N5819 | W10 | S10 | band at the first hole |
| C1 | 100uF 50V | I13 | I11 | plus (long leg) at the first hole, lies flat, body to column X |
| C2 | 100nF | O5 | N5 |  |
| C3 | 100nF | V6 | W6 |  |
| Q1 | FQP27P06 | O17 | O16 O15 | lies flat, **metal side up**, plastic side on the board, body to column A. The first pin is the left leg when you read the print |
| R11 | 1R 1W | P17 | P12 | body 2 mm above the board, see step 2 |
| Z1 | 15 V zener | G14 | E14 | band at the first hole |
| R9 | 10k | G16 | E16 |  |
| R10 | 10k | S17 | X17 |  |
| R1 | 4k7 | T18 | W18 |  |
| R2 | 470R | W16 | S16 |  |
| R3 | 10k | R8 | W8 |  |
| R4 | 4k7 | Q14 | T14 |  |
| R5 | 4k7 | W12 | S12 |  |
| R6 | 1k | S2 | S5 |  |
| R7 | 120R | K7 | K10 |  |
| R8 | 120R | K2 | K6 |  |
| JP1 | 2 x 2 pins | G6 | H6 G7 H7 | pins 1 to 4 in this order |
| JP2 | 2 pins | J9 | J8 |  |
| JP3 | 2 pins | J6 | J5 |  |
| SW1 | B3F-1000 | T5 | W5 T3 W3 | fits only this way round or turned by 180 degrees |
| LED1 | red 3 mm | T2 | U2 | short leg at the first hole, stands upright |
| TP1 | spare pad | U14 |  | no part, spare pad of pin D3 |
<!-- /places -->

</details>

<details>
<summary>Wires on the parts side</summary>

<!-- wires -->
| Wire | From | To | Net | Length |
|---|---|---|---|---|
| W1 | C4 | C16 | 24V_F | 30 mm |
| W2 | L1 | L9 | GND | 20 mm |
| W3 | D5 | D9 | CANH | 10 mm |
| W4 | I5 | I9 | CANL | 10 mm |
| W5 | F6 | F8 | A | 5 mm |
| W6 | L10 | O10 | 5V_REG | 8 mm |
| W7 | Q1 | Q5 | CAN_TX | 10 mm |
| W8 | Q11 | V11 | 3V3 | 13 mm |
<!-- /wires -->

</details>
