# Fingers

> **Status: CAD and design complete, initial prototyping underway.** Every force and stress on this page is calculated.

Start with the hard finger, 62 mm long. It fits most parts. Take the soft finger for round, odd or delicate parts. One screw holds each finger, and all of them fit OLGA Link and OLGA Rail, on both sides. OLGA Iris has its own round fingers: a soft printed sleeve on a steel core, see [its drive](drive_iris.md).

| Finger | For what | Most force per finger |
|---|---|---|
| Hard, 62 mm, with pad | boxes, bars, plates, metal and wood, small parts | 100 N, 80 N for a long time |
| Hard, 80 mm, with pad | the same, deeper in a bin | below 79 N. Above that its foot starts to lift |
| Soft, 62 mm | round, soft or uneven parts, best up to 40 mm wide, 60 mm at most | 40 N, better 30 N |

<!-- source: mechanical/common/FINGERS.md -->

[How it works](README.md) · [Optional parts](../../mechanical/options/README.md) · [Print the parts](../../mechanical/PRINT.md) · [How the fingers were calculated](../../dev/simulation/finray/README.md)

## The hard finger and its pad

![Two hard fingers cut open: orange pad with two ribs in grooves, one screw from the tip into the finger seat](../report/fig/finger_nut_cut.jpg)

```mermaid
flowchart LR
  part[Part] --> pad[Soft pad]
  pad --> finger[Hard finger]
  finger --> key[Cross key]
  finger --> screw[One M5 screw]
  key --> seat[Finger seat]
  screw --> seat
```

The pad gives the friction and the finger gives the strength. The cross key, a small ridge under the finger, stops it from turning and takes the grip force. The screw only holds it down. On OLGA Link it goes into a steel nut that is pressed into the printed knuckle from the front, on OLGA Rail into a thread in the aluminum jaw. So a finger never hangs on a brass insert.

- **Finger:** PET-CF, printed lying on its side. The layers then run along the finger, the strong way.
- **Pad:** TPU 95A, a rubber-like plastic, 2 mm thick. Two ribs slide into two grooves, from the side, until it clicks. No glue. Change it when it is worn.
- **Tip:** only 7 mm thick with the pad. In a bin this matters more than anything else. In a picking simulation with earlier parts and an earlier program, a tip of 7.5 mm emptied 17 of 20 bins. A tip of 8 mm that got thicker faster emptied 5.

<!-- source: mechanical/common/FINGERS.md; mechanical/common/fingers.py PAD_T, TIP_X -->

At 100 N the tip of the 62 mm finger bends by 0.16 mm. The 80 mm finger bends by 0.22 mm. The stress is 7.7 MPa, and we allow 16.

<!-- source: dev/simulation/finray/results/hard_final.csv, mechanical/common/FINGERS.md -->

## The soft finger

![Two soft fingers: a light, flexible body with three fins near the tip, held at the foot by a hard black shell](../img/finger_soft.jpg)

The front wall and the back wall meet at the tip, with three fins between them. When a part presses on the front, the walls bend and the finger lies against the part. So it touches a larger area and presses less at one point.

- **Body:** PEBA 90A, a tough and springy plastic. TPU 95A works too, but folds earlier.
- **Shell:** a hard PET-CF foot, 34 mm high, holds the lower half. The soft body slides over its edge.
- **Not for:** bars over 60 mm, flat plates, and anything heavy. A wide bar rests on the foot of the finger and not on the soft part.

At 20 N the tip moves by 1.9 mm. Do not grip harder than 40 N: more stretches the soft plastic too far.

These fingers bend, but they do not wrap around the part. We left out fingers that do, because of patents that still run.

<!-- source: mechanical/common/FINGERS.md; mechanical/design/arm_study/adaptive.md -->

## Will it hold my part?

Friction holds the part, on two pads:

weight that can hang = 2 x friction x grip force

Example: 30 N per finger and a friction of 0.3, our value for dry plastic. For smooth or oily parts and cardboard take 0.2. That is 2 x 0.3 x 30 = 18 N, or 1.8 kg. This is only the point where a part starts to slide while the hand stands still. A robot that starts and stops needs much more grip, so stay far below. Try it with your part, low over a table. After a power cut or an emergency stop only the springs hold, and that is much less: [how heavy a part may be](../../SAFETY.md#how-heavy-a-part-may-be).

<!-- source: friction 0.3 as in mechanical/common/FINGERS.md, bar pull -->

## Change a finger

You need a 4 mm hex key with a long straight end: 50 mm for the 62 mm fingers, 68 mm for the 80 mm finger.

1. **Open the hand and switch the robot's 24 V off.** Park OLGA Link first. OLGA Rail closes slowly when the power goes. So first put a long wooden block in, 5 mm smaller than the opening. Hold it by its end and keep your hand outside. The block must stop the metal jaws. Between the fingers alone it is no use, because one of them comes off. Then switch off. Never work on an open hand that has power: it can snap shut.
2. Put the key in from the tip and take out the one M5 screw.
3. Lift the finger off. Wipe the seat clean.
4. Put the new finger on. The cross key must drop into its groove, and the finger must sit flat without a gap.
5. Put in the screw, M5 x 16 with its washer. In the hard finger it goes in from the tip. In the soft finger it goes in from the side.
6. Tighten to 0.55 N m. More would crush the plastic under the washer.
7. Tighten again after one day.
8. Tell the program if the length or the mass changed: [software](../../software/README.md).

<!-- source: mechanical/common/FINGERS.md, changing a finger -->

## Key numbers

| | Hard 62 | Hard 80 | Soft 62 |
|---|---|---|---|
| Printed mass, one finger | 37 g | 52 g | 12 g and 16 g for the shell |
| Print time, one finger | about 2 h | about 2 h 50 | about 2 h and 1 h for the shell |
| Pad | 3.9 g, 35 min | 5 g, 43 min | none |
| Tip moves | 0.16 mm at 100 N | 0.22 mm at 100 N | 1.9 mm at 20 N |

<!-- source: mechanical/common/FINGERS.md; mechanical/options/print/parts.csv -->

## Limits, and what gives way first

- **Hard finger:** up to 100 N it has a factor of 2 to our limit. The software does not press harder than that.
- **One finger alone** may touch a part with 30 N or less. It takes the whole force of the motor when the other finger stands free.
- **From the side:** at most 50 N at a fingertip.
- **The pad wears first.** Look for a smooth, shiny face and change it.

## Why it is made this way

You reach the one screw from the tip while the hand stays on the robot, and nothing sticks out at the side. A pad that clicks in can be printed and changed by anybody. We searched the shape of the soft finger with a beam model over some thousand designs. A longer hollow finger of 75 mm looked best at first. It lost against the shorter one with three fins, because that has the same tip height as the hard finger and still works at more force.

<!-- source: dev/simulation/finray/README.md, dev/simulation/finray/compare_final.py, mechanical/common/FINGERS.md -->

## Later: a finger that feels

There is an idea for a touch sensor. Small magnets sit in a soft finger, and a sensor in the shell measures how they move. The board has four free pads for it, J3. The sensor is not designed yet, and there is no way for its cable through the hand. If you want to work on it, start there.

## How to change it

All fingers are in one file: [mechanical/common/fingers.py](../../mechanical/common/fingers.py).

| You want | Value |
|---|---|
| other pad thickness | `PAD_T` |
| thicker or thinner tip | `TIP_X` |
| other back of the hard finger | `BACK` |
| walls, fins and height of the soft finger | `S` |

Your own finger only needs the foot: copy it from the file and draw above it what you like. Then make everything new in [the order of the tools page](../../dev/tools/README.md#the-order), for OLGA Link, OLGA Rail and `options`. Calculate the finger again, too: `python dev/simulation/finray/hard_final.py 62` for a hard finger, or `python dev/simulation/finray/compare_final.py whole` for a soft one.
