# Fingers

All numbers are calculated, not measured. The CAD is `fingers.py`. The version before it is kept in `fingers_v1.py`, only for the comparison runs.

| Finger | Use it for | Force limit, per finger |
|---|---|---|
| Hard, 62 mm | Exact picking, small parts, heavy parts, flat parts, full bins | 100 N for short, 80 N for a long hold |
| Hard, 80 mm | The same, 18 mm more reach | 79 N, above that its foot begins to lift at the front |
| Soft, 62 mm | Round, soft or odd parts up to about 40 mm. The finger bends and has three fins | 40 N, better 30 N |

These fingers fit OLGA Link and OLGA Rail. Left and right are the same part. OLGA Iris has its own round sleeves. The hard and the soft 62 mm finger have the same tip height, so a taught point stays right.

Pictures: `shots/fingers_v2_rail_hard62.png`, `_rail_soft62.png`, `_link_hard62.png`, `_link_soft62.png`, `_hard_section.png`, `_soft_section.png`. The gripper bodies in them are early studies, the fingers are the final ones.

## Change a finger

1. Open the hand and switch the robot's 24 V off. Park OLGA Link first (140 mm), it stays open then. OLGA Rail closes when the power goes: first put a long wooden block between the metal jaws, 5 mm smaller than the opening, hold it by its end, then switch off. Never work on an open hand that has power.
2. Put a straight 4 mm hex key into the finger from the tip side. Loosen the one M5 x 16 screw.
3. Lift the finger off. Put the new one on, with its cross key (5.9 x 1.9 mm) in the groove of the seat.
4. Hard finger: drop the screw with its washer in from the tip side. Soft finger: put them in from the side, through the big opening. They do not fit through the 6 mm key hole.
5. Tighten to about 0.55 N m, by hand. Not more: 0.8 N m would press 15 MPa on the plastic under the washer, 10 MPa is allowed for long.
6. Tighten again after one day. Plastic gives a little under a screw.

The straight part of the key must reach 50 mm down from the tip (62 mm fingers) or 68 mm (80 mm finger). The usual L-key of about 70 mm is enough for 62. For 80 take a long key or a hex screwdriver.

| Screw joint, calculated (`dev/simulation/finray/hard_final.py joint`) | 62 mm | 80 mm | Allowed |
|---|---|---|---|
| Screw force at 0.55 N m (friction guessed, can be 30 % off) | 550 N | 550 N | |
| Pressure under the washer | 10 MPa | 10 MPa | 10 MPa for long, 16 short |
| 100 N on the pad pulls the screw with, worst case | 280 N | 370 N | 550 N |
| The front of the foot starts to lift when the screw force is under | 530 N | 690 N | |
| 50 N sideways needs a screw force of | 250 N | 280 N | 550 N |
| Cross key alone takes 100 N: pressure / shear | 2.6 / 0.6 MPa | 2.6 / 0.6 MPa | 16 / 4.6 MPa |

- Thread in the seat: 4.3 mm in the steel flange nut of OLGA Link, 6.0 mm in the aluminum jaw of OLGA Rail. Both are enough for M5.
- With a tight screw, friction carries the grip force together with the cross key. Sideways only the screw holds, the key runs that way.
- At 100 N the foot of the 80 mm finger lifts a little at the front. The tip then moves up to 0.06 mm more (62: 0.03 mm). The stress in the blade stays the same.
- The cross key has 0.15 mm play in its groove. A print can be 0.15 mm off, so it may be tight (file it) or have up to 0.45 mm play. Push the finger back against the groove before you tighten.

## Hard finger

A slim blade on a strong root. The back is one line from the foot to the blade, so no step can hang on the wall of a bin. The body is PET-CF, the pad is TPU 95A, 2 mm thick.

| Thickness with pad, mm | at the tip | 10 below | 17 below | 20 below | 30 below |
|---|---|---|---|---|---|
| New, 62 | 7.0 | 8.3 | 9.2 | 10.6 | 19.4 |
| New, 80 | 7.0 | 8.3 | 9.1 | 10.2 | 17.1 |
| Old, 62 | 8.0 | 10.7 | 12.8 | 13.9 | 18.3 |

Why slim: in the picking simulation (`dev/simulation/mujoco/README.md`, "What if", 20 bins each) a finger of 7.5 mm at the tip and 9.2 mm 17 mm higher up emptied 17 bins. One of 8 and 12.6 mm emptied 5. The new finger itself was not run there. Below 30 mm from the tip the new 62 is a little thicker than the old one.

| Calculated (finite elements, `dev/simulation/finray/hard_final.py`) | 62 mm | 80 mm | Allowed, short |
|---|---|---|---|
| 100 N on the pad, 5 mm below the tip: moves at that point | 0.16 mm | 0.22 mm | |
| The same: stress along / across the layers | 7.7 / 3.3 MPa | 7.7 / 3.7 MPa | 16 / 8 MPa |
| The same: safety factor | 2.1 | 2.1 | 2 wanted |
| 50 N sideways: moves | 0.05 mm | 0.08 mm | |
| 50 N sideways: safety factor | 2.3 | 3.5 | 2 wanted |

- This is the limit. Versions with 6.6 to 6.8 mm at the tip came to 1.6 to 1.9.
- Held for a long time PET-CF is allowed only 10 / 5 MPa. Against that the factor is 1.3 at 100 N and 1.6 at 80 N.
- By hand (beam, real sections) the largest stress is 5.6 MPa (62) and 5.8 MPa (80), where the key channel leaves the back. The corner there makes it 7.5 to 7.7.
- The sideways number is less sure. One sharp corner gave 1.9 with a coarser mesh.
- The pad is not counted. The seat of the gripper is taken as stiff.

### Pad

- The pad hangs in two dovetail grooves that run ACROSS the finger. Slide it in from the open side until it clicks. No glue. The finger can stay on the gripper.
- A part that is pulled toward the tip cannot take the pad with it, the grooves block that way. 60 N is about 0.4 MPa in the two ribs.
- Sideways a closed wall holds it one way. The other way only two small click bumps and the grip itself hold it. The two fingers are turned, so one of the two pads always has its wall on the right side. If a pad creeps out, add a drop of glue.
- The old groove along the finger did not pass the print check: its upper lip starts in the air over 58 mm.
- Play is 0.12 mm and each rib hooks 0.44 mm under the lip on each side. With a bad print it is only about 0.14 mm. By a rough hand estimate it still takes more than 100 N to tear the pad straight off. Print one finger and one pad first and try it.
- The pad has small cross grooves and one V groove for upright round parts. The last 8 mm at the tip have no V groove.

## Soft finger

Two parts: a body of PEBA 90A with three fins, and a hard PET-CF shell, 34 mm high, behind and under it. The front face stands back 6 mm at the bottom and leans forward to the tip.

Compared with the same calculation (`dev/simulation/finray/compare_final.py`), friction 0.3, 20 N grip, per finger:

| | **New, 62, 3 fins** | Old CAD, 62, 2 ribs | Study pick, 75, hollow | Study pick cut to 62 |
|---|---|---|---|---|
| Tip / middle moves back, mm | 1.9 / 2.4 | 1.9 / 3.5 | 1.5 / 6.6 | 1.4 / 3.6 |
| Wrap on a 20 / 40 mm bar, degrees | 12 / 9 | 14 / 26 | 14 / 45 | 14 / 29 |
| Bar starts to slide, 20 / 40 / 80, N | 13.7 / 10.9 / **0** | 13.6 / 7.4 / 2.0 | 15.4 / 9.7 / 1.9 | 15.2 / -0.8 / 2.0 |
| Largest pull, grip force kept, N | 13.3 / 14.1 / 14.0 | 13.6 / 14.1 / 13.4 | 15.6 / 15.2 / 13.2 | 15.3 / 15.0 / 13.0 |
| Largest pull, gripper still, grip up to 50 N, N | 25 / 32 / **12** | 29 / 33 / 3 | 30 / 30 / 15 | 29 / 32 / 2 |
| Bars of 10 to 40 mm at all heights: starts to slide, mean, N | 7.8 | 4.4 | 5.9 | 4.0 |
| Places where the finger pushes the bar out by itself | 3 % (1 of 30) | 13 % | 7 % | 13 % |
| Stiff sideways, N per mm | 9.6 | 4.5 | 4.8 | 8.2 |
| Push on the tip before it folds, N | 129 | 96 | 79 | 98 |
| Largest strain at 40 N | 12 % | 12 % | 10 % | 9 % |

The bold numbers come from the drawn part with its solid foot (`compare_final.py whole`). The other model leaves the foot out and gave 2.0 and 31 N there. That was wrong: an 80 mm bar rests on the foot, not on the soft wall.

**Why the new one.** It has the height of the hard finger, it has fins, the shell is low, and a straight key fits from the tip side. It holds more evenly over its height, does not push out bars of 10 to 40 mm (only one right at the foot, 42 mm below the tip), and is twice as stiff sideways as the old CAD.

**What it does worse.** It wraps less than the 75 mm finger (9 against 45 degrees on a 40 mm bar), its middle is stiffer, and with the grip force kept it holds 1 to 2 N less on 20 and 40 mm bars.

- The soft finger of the first design, in the same calculation, starts to slide later: 10.1 N on average, and 10 N on an 80 mm bar. But it uses 55 instead of 8 cm3 of soft plastic, is three times softer sideways (3.1 N per mm) and holds about the same with the grip force kept (11 to 12 N).
- **Not for bars over about 60 mm.** The solid foot stands 5.4 mm further forward than the wall. With 2 mm of finger below them, thicker bars rest on the foot. They come loose at once and are first pushed out with 2 N (80 mm) to 5 N (70 mm). Only after 12 to 17 mm of sliding the finger holds 10 N. Use the hard finger for them and for flat parts.
- Bars of 50 and 60 mm still sit on the soft wall. They start to slide at 9 and 7 N.
- From the pad plane to its back it is 9 mm deep near the tip and 18.5 mm deep 17 mm lower down (hard finger: 7.3 and 9.2 mm). In a full bin the hard finger gets in much better.
- At 40 N the tip moves 4.0 mm and the middle 4.9 mm.
- No wall folds up to 80 N with the plastic we count on. With softer plastic (E 50) or TPU 95A the tip folds at 60 to 66 N. The limit of 40 N comes from the strain.
- The 6 mm key hole IS counted: each wall and fin it goes through gets only the width that is left. It costs little: strain 12 % instead of 10 %, tip 1.94 mm instead of 1.87.
- At the edge of the hole the strain is higher, about 1.6 times by estimate.
- Real PEBA can differ. With a softer plastic (E 50 instead of 75 MPa) the tip moves 2.9 mm at 20 N and the strain is 17 % at 40 N. With friction 0.2 the hold falls to about 11 N.
- A second calculation with solid elements gives the same tip travel within 0.1 mm and the same pull within 1 N at the start of sliding. The largest pull differs by up to 10 %. The key hole was not in that check. The drawn part with its foot gives 13.2, 11.5 and 8.0 N at the start of sliding against 13.6, 10.9 and 7.9 N (20 and 40 mm bar near the tip, 20 mm bar lower down).
- By hand: grip force x tan(friction angle + lean of the face) gives 12.7, 10.6 and 8.7 N for the same three. The hold comes from the leaning face.
- Assembly: push the soft body onto the shell from the side. The toe goes under the front edge, a ridge holds the back. Then put in the screw with its washer from the side. The washer sits on the hard shell.

### Corrected against the earlier version of this page

- The pulls of 29, 42 and 3 N at 20 N grip were for a gripper that stands still while the bar pushes the grip force up to 57 and 86 N. With the grip force kept it is about 14 N. Counted the same way the 75 mm finger gives 30, 44 and 15 N.
- "A wall would snap over at 54 N" is wrong. 54 N was the last step of that run. Pushed on to 103 N nothing folded.

### Touch sensor later

There is no pocket and no magnet now. A thicker shell on the same foot has room for a pocket of about 4.4 x 18 x 22 mm. Magnets need a new print of the soft body. This is an idea, not drawn and not checked.

## Printing

From Bambu Studio through `cadkit/printing.py`: 0.4 mm nozzle, solid, no supports, for ONE part. You need two of each. All parts of all three sets together cost about 11 US$ of plastic.

| Part | Plastic | Side on the bed | Time | Plastic used |
|---|---|---|---|---|
| Hard Finger 62 | PET-CF | flat side | about 2 h 05 | 37 g |
| Hard Finger 80 | PET-CF | flat side | about 2 h 50 | 51 g |
| TPU Pad 62 | TPU 95A | grip face | 35 min | 3.9 g |
| TPU Pad 80 | TPU 95A | grip face | 43 min | 5.0 g |
| Soft Finger 62 | PEBA 90A | flat side | 2 h 03 | 11.8 g |
| Finger Shell | PET-CF | flat side | 57 min | 15.8 g |

- The print check gives no FIX. It gives one LOOK, for the Hard Finger 80: a ledge of 1.9 mm (1 mm2) hangs free where the key channel leaves the back. It may sag a little inside the channel. Nothing touches it there.
- The longest bridge is 4.6 mm (62) and 6.3 mm (80), in the roof of the key channel.
- Print the hard finger on its side. Then the layers run along the finger, the strong way.
- Dry PET-CF, PEBA and TPU before printing.

## For the CAD tables

`finger_parts(kind, length)` gives `(PARTS, CH, FITS)` in the groups `finR` and `finL`. Kinds: `'hard'` with 62 or 80, `'soft'` with 62. The gripper gives `finR` and `finL` as frames on its finger seat: x = 0 is the pad face when closed.
Screw and washer are included: one M5 x 16 and one M5 washer per finger. The screw goes 6.5 mm into the seat.
The Sensor Cap is gone. No other script names it today.
