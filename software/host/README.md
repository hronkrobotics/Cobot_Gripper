# Python and the command line

One Python class and one command, `cobot-gripper`, for OLGA Link, OLGA Rail and OLGA Iris. The board says which hand it is. You need Python 3.10 or newer.

> So far this ran only against simulated hands. **Springs close the fingers without power, so hands out. Never 24 V together with a normal USB cable.** [All warnings](../README.md)

## First grip

In the main folder of the repository:

    pip install -e software/host

### Without a hand

    cobot-gripper sim link --part 60                         # or rail, or iris. Leave this window open

    cobot-gripper -p socket://127.0.0.1:5020 activate        # in a second window
    cobot-gripper -p socket://127.0.0.1:5020 move 70
    cobot-gripper -p socket://127.0.0.1:5020 close --force 20
    cobot-gripper -p socket://127.0.0.1:5020 status

`--part 60` puts a simulated part of 60 mm between the fingers.

### With a hand

It must be [tested](../firmware_ak/README.md#2-first-start-step-by-step) and homed. If `status` says "home it first", do [part E of the first start](../firmware_ak/README.md#e-all-springs-in-home). Use a USB to RS485 adapter, or a USB cable with its 5 V wire cut.

    cobot-gripper ports                      # which port is it
    cobot-gripper -p COM5 activate           # after every power on
    cobot-gripper -p COM5 move 70            # 10 mm wider than the part
    cobot-gripper -p COM5 close --force 20   # put a part of 60 mm between the pads first, with pliers
    cobot-gripper -p COM5 status
    cobot-gripper -p COM5 move 70            # the part comes free
    cobot-gripper -p COM5 park               # before you switch the 24 V off

After `park` OLGA Link stays open without power. OLGA Rail and OLGA Iris cannot do that, their fingers close.

## Python

```python
from cobot_gripper import Gripper

with Gripper('COM5') as g:                # or '/dev/ttyUSB0', 'socket://127.0.0.1:5020', 'sim:link'
    g.activate()
    g.open(70)                            # 10 mm wider than the part
    s = g.close(width=60, force=20)       # leave width out if you do not know it
    if s.holding:
        print(f'about {s.mm:.0f} mm wide')
    print(g.warnings())                   # [] = all is well
    g.open(70)
    g.park()                              # at the end of the work
```

`'sim:link'`, `'sim:rail'` and `'sim:iris'` have no part between the fingers, so `holding` is False. For a part use the simulator in its own window, as above.

| Call | What it does |
|---|---|
| `home('rail', confirmed=True)` | once after the assembly, 13 to 20 s. Finds both ends, stores the type. OLGA Rail and OLGA Link end open, OLGA Iris at 12 mm |
| `activate()` | after every power on or fault. Moves nothing, except that open fingers close first. A parked hand stays parked. After a fault only the springs hold a part for a moment, so support a heavy one |
| `move(mm, speed=60, force=30, width=0)` | to an opening of 0 to 140 mm. OLGA Iris: 0 to 150 mm, the diameter of a round part between its three fingers. Closed on nothing it reads 2 to 3 |
| `open()`, `close(width=0)` | the same, with useful standard values. `open()` opens as far as the hand goes, `open(70)` to 70 mm. OLGA Iris: always `open(width + 10)`, see [how long it may wait open](#how-long-may-it-wait-open) |
| `park()` | the empty hand goes to where it may wait for ever. True = it also stays open without power (OLGA Link). Refused while a part is held |
| `stop()`, `off()` | stand still, a grip stays a grip. Motor off, only the springs hold |
| `status()` | `.mm` `.ready` `.moving` `.holding` `.arrived` `.fault`. Fast |
| `is_holding()`, `parked` | True or False. Also right after an activation |
| `warnings()` | texts for people: less force than asked, motor warm, open too far for a long wait, brake broken |
| `reserve()` | `.heat` in %, `.wait_opening` mm, `.possible_force` N at this opening, `.brake_current` A |
| `details()` | everything: supply voltage, temperature, type, reason of a stop, tip height and so on |
| `settings()`, `set('peak_current', 0.6)` | only after `off()` |

- **Speed** is mm/s of each finger, 10 to 125. **Force** is N on each finger, 5 to 100. The force is calculated from the motor current. Nothing measures it.
- **Width** makes it faster: the fingers go fast and slow down just before the part. Without it they close at a speed that suits the force, 33 mm/s for 10 N. OLGA Iris has stiffer fingers, so it comes slower: 25 mm/s for 10 N.
- **A grip needs a moment.** `close()` waits half a second after the first touch, until the full force is there. With `wait=False` do that yourself before you lift.
- **`.mm` of a held part is a little too small**, because the fingers bend: about 0.1 mm for each N (assumed), on OLGA Iris about 0.04 mm (calculated). To measure a width, close with 10 N, then the error is about 1 mm, on OLGA Iris about 0.4 mm.
- **Ctrl+C or an error inside the `with` block stops moving fingers at once.** Another thread may call `stop()` too.
- All moves wait until the fingers stop. With `wait=False` call `g.wait()` or `g.status()` yourself: after 1.25 s without a message the gripper stops. A grip stays a grip.
- Problems raise `GripperError`, `ModbusError` (no or bad reply) or `ValueError` (number out of range), with a text that says what to do.
- **`BrakeBroken`** is a `GripperError` that cannot wait: a resistor on the board gets very hot. Your program must switch the 24 V of the gripper off at once, then stop. A part stays in the springs.
- **`BoardSilent`** is a `ModbusError` that cannot wait either: no good reply for 4 s, or the port is gone that long. It comes only if you ask for it with `Gripper(port, patience=PATIENCE)`, and that is right for every program that moves an arm. `how_off='...'` adds your own sentence on how to switch the 24 V off. After that every call fails until you start the program again. Without `patience` a silent board gives a normal `ModbusError` after three tries.

All registers: [../registers](../registers/README.md). The names in `cobot_gripper/gripper_registers.py` come from there, do not edit that file.

## Homing

Once after the assembly, and again after changing the motor, fingers, pads, springs or grease: `cobot-gripper -p COM5 home link`, `home rail` or `home iris`. **The fingers move.** Nothing may be between them. The wrong type and a thick part are noticed, something thinner than about 5 mm is not. So look at the end: the pads must touch.

## If something does not work

| Text | Try |
|---|---|
| no reply from the gripper | 24 V on? Right port? On RS485 swap A and B |
| **switch the 24 V off now** | the brake on the board is broken. Do it, support the part, repair the board |
| home it first | `cobot-gripper home rail`, `home link` or `home iris` |
| the pads do not meet where they should | something was between the fingers. Home it again |
| the travel or the springs do not fit this gripper type | home it as the type that it is |
| does not stay parked | dirt or wear at the cam of OLGA Link. The motor holds the hand open now, so without the 24 V it closes |
| less force than asked | the part is too wide for that force, or the motor is warm. See [the table](#how-hard-does-it-grip-and-how-long) |
| stopped before the target ... no message for too long | your program did not ask for the status for 1.25 s |
| 24 V too low | thin cable, or the supply limits the current. Lower it: `off`, then `settings peak_current 0.6` |
| not possible in this state | activate first |

## How long may it wait open?

<!-- numbers, written by make_geometry.py in software/host, do not edit -->
- **OLGA Rail** holds itself open with the motor. Let it wait at 90 mm or less, there it never gets too warm. Go to 140 mm only for the moment you need it.
- **OLGA Link** parks when it is told to open to 140 mm. The motor then lets go, and the hand may stay open as long as you like. Not parked it may wait at 58 mm or less.
- **OLGA Iris** holds itself open with the motor too, and the motor never gets too warm. But if the motor driver stops, the springs shut the hand at once, and after a long way the printed teeth can break. Open it only about 10 mm wider than the next part, and let the empty hand wait at 12 mm or less.
<!-- end of numbers -->

- `warnings()` says when an empty hand stands too far open for a break. On OLGA Rail and OLGA Link the motor gets too warm there after a while. The gripper never closes because of that, but the next grip is weaker.

## How hard does it grip, and how long?

<!-- numbers, written by make_geometry.py in software/host, do not edit -->
| Part between the pads, mm | 0 | 20 | 40 | 60 | 80 | 100 | 120 | 130 | 134 | 140 | 150 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Rail, springs alone, 24 V off, N | 22 | 27 | 31 | 36 | 41 | 46 | 50 | 53 | 54 | 55 | - |
| Rail, for a short time, N | 97 | 97 | 97 | 97 | 96 | 96 | 96 | 96 | 96 | 96 | - |
| Link, springs alone, 24 V off, N | 29 | 31 | 34 | 36 | 39 | 43 | 46 | 48 | 48 | 49 | - |
| Link, for a short time, N | 83 | 88 | 91 | 95 | 96 | 99 | 92 | 86 | 84 | 49 | - |
| Iris, springs alone, 24 V off, N | 7 | 8 | 9 | 11 | 14 | 17 | 22 | 26 | 29 | 33 | 47 |
| Iris, at most, N | 22 | 22 | 23 | 25 | 27 | 31 | 37 | 37 | 38 | 41 | 53 |

Force on each finger. Calculated from the motion files, not measured. For hours: OLGA Rail 60 N or less on every part. OLGA Link 45 N or less on parts up to 100 mm, and 35 N or less on wider parts. OLGA Iris 20 N or less on every part.

Without power the springs of OLGA Link press a part wider than 100 mm with 43 to 49 N, a little more than our limit for the plastic for hours. So do not leave a wide part in the hand for many hours with the power off. With power the motor holds the springs back.

With a part of more than 134 mm count only on the springs of OLGA Link: at the first touch its motor can add almost nothing there.
<!-- end of numbers -->

- **"For hours" counts the heat of the motor and the plastic, which creeps.** After half an hour with more force `status` shows `long_hold`, and `warnings()` says so. It is only a warning, the grip stays. The force that is always right for your hand stands under the table.
- Ask for more than possible, and it grips with what it can. `status` then says `limited`, and shows the force.
- A grip of 100 N gets weaker after one to five minutes, slowly. The part is never let go because of heat.
- A gentle grip on a wide part warms the motor too, because it holds the springs back. Parts wider than 80 mm: 15 N or more on OLGA Rail and OLGA Link (calculated).

## Where the fingertips are

OLGA Rail and OLGA Iris keep their tips at one height. **The tips of OLGA Link swing on arcs: fully open they are about 20 mm nearer to the robot than closed.** With the gripper pointing down: opening lifts the tips, closing pushes them down. If it closes on a flat part, they would push into the table.

```python
from cobot_gripper.geometry import tip_height, tip_move, dip, payload, heaviest_part

tip_height('link', mm=60)               # robot flange to fingertip at 60 mm opening = Z of the tool center point
tip_height('link', mm=60, finger=80)    # with 80 mm fingers. 'soft' = soft fingers
tip_move('link', start=140, end=60)     # about -20: the robot must go 20 mm AWAY from the table while the fingers close from 140 to 60
dip('link', start=140, end=0)           # about 1.7: how much deeper than at the end the tips go on the way
payload('link', part_kg=0.2)            # kg and center of mass with a 0.2 kg part, for the robot settings
heaviest_part('link')                   # kg at the fingertips on a CR3, by bending moment. That is our own reading of its manual
```

**The easy way without moving along:** set the tool center point for the width of the part, and let the robot stand still while the fingers close. Open tips are then higher than the part needs, never lower, down to about 40 mm width. For thinner parts keep 2 mm of air. The way with moving along is only needed if the open fingers must reach the table too.

The same on the command line: `cobot-gripper tips link`, `cobot-gripper tips link 140 60` and `cobot-gripper load link --part 0.2`.

## Tests on the bench

These tools draw pictures and need statistics: `pip install -e "software/host[plot]" scipy`. Type all commands in the main folder of the repository. The sheets come from the test plan in [dev/tests](../../dev/tests). The tool does the moves of one sheet in the given order, asks for what you read, and saves after every row. Stop with Ctrl+C and go on later with the same command.

    python dev/tests/plan.py rail
    cobot-gripper -p COM5 bench dev/tests/data/rail/T13_speed.csv
    python dev/tests/analyse.py dev/tests/data/rail

| Sheet | You read | The gripper fills in |
|---|---|---|
| T10 repeatability | caliper. OLGA Iris: the gap between fingers 1 and 2 | |
| T11 force against command, T12 force over opening | scale | its own force |
| T13 speed | video, supply current | its own time, if you press Enter |
| T14 contact peak | load cell | |
| T17 heat, 90 minutes without a break | four thermometers, supply current | driver temperature |
| T18 false contacts | nothing | everything |

- Before T11, T12, T14 and T17 the tool touches the block gently and asks you if all fingers touch. One finger that touches alone gets the whole force of the motor and can break.
- After T10, T13 and T18 the empty hand goes to where it may wait. After the other sheets the block is still between the fingers: take it away, then type `cobot-gripper park`.
- The course of every move goes to `logs/` next to the sheet, with a picture. Single moves: `cobot-gripper move 60 --log a.csv`, then `cobot-gripper plot a.csv`.
- Wear test T21: `cobot-gripper cycle 1000` opens to 100 mm and closes with 50 N on the block, a thousand times. OLGA Iris opens to 60 mm and closes with 20 N on its round block of 50 mm.
- If something stops a move that should reach its target, the tool stops and the row stays empty.
- The simulated gripper never writes into a sheet. It makes a copy that ends in `_simulated.csv` and says "made up". Delete these before you run `analyse.py`.

## Tests

`python software/test.py` in the main folder runs the tests of this package and all others.
