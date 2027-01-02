# The thermal fuse in the robot lead

[Back to the board](../README.md)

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

## Make the lead

Too much heat opens the fuse while you solder, and you cannot see that. So keep to the lengths. The wire from the plug to the fuse is 40 mm long. The wire from the fuse to the gray wire is 80 mm long, because it has to come back from R11 to the plug first. A shorter one would pull at the fuse. You need long nose pliers, shrink sleeve, a rubber band and polyimide tape (Kapton, list no. E95).

![The fuse lead, drawn to scale: 30 mm of bare lead and 40 mm of wire to the plug, and the folded lead with 80 mm of wire to the robot cable](fuse_lead.png)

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

## Lay it on R11

Do this with the board still outside the hand, the power off, both plugs in, and the XIAO, U2 and U4 in their sockets.

![The fuse lies on R11, the fold ends before the middle of row 18, and both wires run over U4 and JP1 to the plug J1](fuse_on_r11.png)

1. Cut two strips of polyimide tape, 5 mm wide and 60 mm long.
2. Pull one strip halfway through the 2 mm gap under R11, sticky side up, beside rows 13 and 14. Tweezers help. The legs of Q1 are in the way further up.
3. Lay the fuse on top of R11, along it. The fold points to row 18, both leads point to row 1.
4. **Push the fuse toward row 1 until the fold does not reach the middle of the holes in row 18.** In OLGA Link the cam disc turns there, 2.5 mm inside the edge of the board. A fold that sticks out further rubs on it, and the fold carries 24 V. The other end of the fuse now stands over the gap between U4 and the XIAO. That is right, about 7 mm of the fuse still lie on R11.
5. Pull both ends of the strip up, over the fuse and down on the other side. Press them on. Do the same with the second strip. The fuse must touch R11 and must not slide.
6. Use no nylon tie and no shrink sleeve at R11. R11 can get hotter than they stand.
7. Lead both wires to the left over U4, side by side, then over the pins of JP1 to the plug J1. Keep them flat and away from Q1.
8. Look along row 18 from the side. The fold still does not reach the middle of the holes.

There is room for this in all three hands, but it is tight. In the 3D model the cam disc of OLGA Link passes 1.0 mm beside the fold, and the rear door stands 1.1 mm beside the wire at J1. In OLGA Rail and OLGA Iris the wires pass 1.0 mm below the motor, so nothing may stand higher than 12 mm above the board. The model was made for the SETfuse C2 only.

## Open one on purpose, before you trust it

You need a second fuse and a second R11 (list no. E33). Work on a ceramic tile, away from everything that burns, with the window open and glasses on. Bind the fuse to the resistor with the tape as above, also shifted by the same amount. Connect both in series to the bench supply. Set the voltage to 24 V and the current limit to 2 A, then switch on. That puts 4 W into R11. The fuse must open, the current goes to zero and stays there, also when all is cold. Write down the time. Nobody knows it yet. Let everything cool for 10 minutes before you touch it. Not open after 2 minutes: switch off and do not count on the fuse. Bind it tighter and try again.

## What it does not do

* It does not notice a Q1 that only leaks. Then Q1 takes most of the heat and R11 stays cooler. The board still runs in this case and reports fault 12, detail 15. Switch the 24 V off at once.
* It may stay closed on a weak tool port. 0.6 A puts only 0.4 W into R11, less than its rating.
* It can open without a fault when it gets too warm in normal work. Q1 stands close to it and may reach 100 °C. Then the hand creeps shut, as with a pulled plug. Test step 7 checks the temperature.
* It does not protect the port of the robot, and it does not help against the [snap with 24 V on](BRAKE.md#known-limits-and-the-next-board-version).

## When it has opened

The board is dark and RS485 is silent, but the robot still gives 24 V. Switch off. The hand must be closed before you take the board out, because without the board it has no brake. Replace Q1, R11 and the fuse, and find out why Q1 broke. Never bridge the fuse. Then do test steps 1 to 5 again, and stage 2 of the brake test [T06](../../../dev/tests/protocols/2_brake_and_size.md#t06-closing-without-power) before the first use.

## Other parts

The Cantherm SDF DF119S from DigiKey opens at 114 to 119 °C and is easier to get. Its data sheet gives only an AC rating, 10 A at 250 V, and says nothing about DC. Its metal case is connected to one lead, so 24 V sit on it: wrap it in two layers of tape and connect the lead on the side of the metal case to the plug. A resistor that works as a fuse does not do the job here: such a 1 W type (Yageo FKN) opens within 60 seconds at 36 times its power, and this fault gives only 2 to 7 W.
