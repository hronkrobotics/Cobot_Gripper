# The drive of OLGA Link

> **Status: CAD and design complete, initial prototyping underway.** Every force, time and play on this page is calculated.

The motor turns a disc with two spiral grooves. The grooves swing the arms, and the arms carry the fingers. One full stroke takes <!--=link.motor_turn_deg-->262<!--/--> degrees of the motor, less than one turn.

| | |
|---|---|
| Opening | 0 to <!--=link.opening_mm-->140<!--/--> mm |
| Grip force for hours, per finger | <!--=link.hours_0_N-->60<!--/--> N closed, <!--=link.hours_80_N-->48<!--/--> N at 80 mm, <!--=link.hours_wide_N-->35<!--/--> N at <!--=link.grip_wide_mm-->134<!--/--> mm |
| Springs alone, per finger | <!--=link.springs_closed_N-->29<!--/--> N closed, <!--=link.springs_open_N-->49<!--/--> N open |
| Play at a fingertip | <!--=link.play_mm-->0.05<!--/--> mm |
| Open hand | parks without power |

[How it works](README.md) · [Build it](../../mechanical/link/BUILD.md) · [Every detail of the design](../../mechanical/link/DESIGN.md) · [Body and foot](body_and_foot.md)

![OLGA Link without its front shell: the black cam disc in the middle, two lever plates on it, and two parallel arms for each finger](../img/link_drive_cut.jpg)

## How it works

```mermaid
flowchart LR
  motor[Motor] --> cam[Cam disc, two grooves]
  cam --> roller[Roller in each groove]
  roller --> lever[Lever plate]
  lever --> inner[Inner arm]
  inner --> knuckle[Knuckle]
  outer[Outer arm] --> knuckle
  spring[Spring] --> inner
  spring --> outer
  knuckle --> finger[Finger]
```

Follow one side from left to right. The motor pushes the roller, the lever turns the inner arm, and the outer arm keeps the finger upright. The spring sits between the two arms and pulls the same way: closed.

- **Cam disc.** A cam is a disc with a shaped track. Ours is milled aluminum, 89.4 mm wide, with one groove for each finger. The two sides move as a mirror image. The two grooves are not the same curve, because one motor direction has to drive both sides.
- **Roller.** A small ball bearing, 13 mm wide, runs in the groove. It rolls, so there is little friction.
- **Lever plate.** The roller sits on its lower end, 26.85 mm from the pivot. The plate is screwed to the inner arm and turns it.
- **Two arms per finger.** Both are 78 mm long and their pivots stand in the same pattern above and below. This shape is a parallelogram. The finger moves sideways on an arc but never tilts.
- **Knuckle.** It joins the tips of both arms. The finger sits on it.
- **Spring between the arms.** When the hand opens, the arms come closer to each other and press the spring.

<!-- source: mechanical/link/params.py R, LEV_R, ROLL_R and calc.py disc dia -->

### Parking

![Cam disc and lever plates of OLGA Link, closed on the left and parked on the right](../img/link_cam_pair.jpg)

The last 5 degrees of each groove are part of a circle round the motor. On a circle the roller cannot push the disc round. So the springs press, but nothing turns, and the motor can let go. The hand stays wide open without power.

An open hand that is **not** parked closes when the power goes. The last half millimeter makes the difference. The board tells you if the hand is parked.

<!-- source: mechanical/link/params.py PARK; software/firmware_ak/CONTROL.md, Parking -->

### The spring and its lock

![OLGA Link cut through the middle: a spring on a printed post and tube between the two arms of each finger, the round motor below, the green board at the bottom](../img/link_springs_cut.jpg)

Each spring sits on a printed post and a printed tube that slide into each other. The three parts together are the spring cartridge. Post and tube guide the spring, so it cannot bend out.

**The cartridge holds about 140 N when it is locked. Wear glasses, and lock it before you take it in or out.** Turn the two flanges against each other by about 60 degrees. The post has a single line. Over the two lines of the tube it shows LOCK, over the one line WORK. The cable tie goes round both flanges while the vise is still closed.

<!-- source: mechanical/link/DESIGN.md and steps.json, spring cartridge -->

## The formulas that matter

**Grip force.** One finger presses with

```
F = 1000 x T x 0.93 / r + S

T   motor torque in N m
r   how much the hand opens per turn of the cam, in mm per radian (1 radian = 57.3 degrees)
S   what the springs add at the pad, in N
0.93 is the share that is left after friction
```

Why r and not half of it: both fingers share the torque, and each one moves half of the opening. The two halves cancel.

Example, 70 mm open, with the torque that the motor may hold without a time limit:

- T is <!--=link.torque_always_Nm-->1.25<!--/--> N m, r is 36.0 mm per radian, S is 37.8 N.
- The motor gives 1250 x 0.93 / 36.0 = 32.3 N.
- With the springs that makes 32.3 + 37.8 = 70 N. The plastic round the glued pins allows less for hours, <!--=link.hours_70_N-->50<!--/--> N, so that is the limit.

<!-- source: mechanical/link/calc.py, table CAM AND GRIP -->

**Spring force.** A spring pushes with its stiffness times the way it is pressed. Closed, our spring is pressed from 101.6 to 60.0 mm:

2.802 N/mm x (101.6 - 60.0) mm = 117 N. The arms turn this into about 28 N at the pad. Open, the spring is 41.3 mm long, pushes with 169 N, and gives about 49 N at the pad.

<!-- source: mechanical/link/calc.py, SPRING McMaster 9657K517 -->

**Play.** Play is how far a fingertip moves by hand when the motor stands still. The groove is a little wider than the roller, and the gearbox of the motor has play too. Without springs this adds up to <!--=link.play_no_springs_mm-->0.53<!--/--> mm. The springs press each roller against one wall of its groove. Then only the ball bearings are left: <!--=link.play_mm-->0.05<!--/--> mm, at most about <!--=link.play_high_mm-->0.07<!--/--> mm.

There is one catch. When the grip gets stronger than the spring force, the roller changes to the other wall. The fingertip then gives by about 0.3 mm, once. This happens near 29 N when closed and 48 N at 134 mm. For fine work choose a force well below or well above it.

<!-- source: mechanical/link/calc.py, FREE PLAY -->

## Grip force over the opening

Force per finger in N, motor and springs together:

| Opening | For hours | For a short time | Springs alone |
|---|---|---|---|
| closed | <!--=link.hours_0_N-->60<!--/--> | <!--=link.grip_short_0_N-->83<!--/--> | <!--=link.springs_0_N-->29<!--/--> |
| 40 mm | <!--=link.hours_40_N-->54<!--/--> | <!--=link.grip_short_40_N-->91<!--/--> | <!--=link.springs_40_N-->34<!--/--> |
| 70 mm | <!--=link.hours_70_N-->50<!--/--> | <!--=link.grip_short_70_N-->95<!--/--> | <!--=link.springs_70_N-->38<!--/--> |
| 100 mm | <!--=link.hours_100_N-->45<!--/--> | <!--=link.grip_short_100_N-->99<!--/--> | <!--=link.springs_100_N-->43<!--/--> |
| <!--=link.grip_wide_mm-->134<!--/--> mm | <!--=link.hours_wide_N-->35<!--/--> | <!--=link.grip_short_wide_N-->84<!--/--> | <!--=link.springs_wide_N-->48<!--/--> |
| 140 mm | - | - | <!--=link.springs_140_N-->49<!--/--> |

"For hours" is what the plastic round the glued pins of the outer arms takes. The motor could hold 65 to 70 N without getting hotter than 60 °C. On parts wider than about 100 mm the springs alone press harder than the plastic should carry for hours. With the power on the motor holds them back when you ask for 35 N or less. So do not leave a wide part in the hand for many hours with the power off.

"For a short time" means about four minutes: the motor may give its full 2.43 N m for <!--=link.torque_short_s-->275<!--/--> seconds. Then the firmware lowers the force slowly. Between <!--=link.grip_wide_mm-->134<!--/--> and 140 mm the groove turns into the parking place, so only the springs grip there.

## Key numbers

| | |
|---|---|
| Motor | CubeMars AK45-10, lies across the hand |
| Full stroke with our firmware | opens in <!--=link.open_time_s-->0.6<!--/--> s, closes in <!--=link.close_time_s-->1.1<!--/--> s |
| Opening against the springs | up to 1.65 N m |
| Fingertip gives way under 50 N grip | <!--=link.give_grip_50N_mm-->0.67<!--/--> mm in the middle of the pad, without shells, finger and tilting bearings. All parts together, at the very tip: up to <!--=fea.link_give_grip_50N_mm-->2.17<!--/--> mm. A large part of that is the small tilt of the pivot bearings, an estimate |
| Fingertip gives way under 50 N from the side | up to <!--=fea.link_give_side_50N_mm-->1.68<!--/--> mm |
| Height of the fingertip | <!--=link.tip_closed_mm-->230.8<!--/--> mm closed, <!--=link.tip_open_mm-->211.1<!--/--> mm open |
| Wait open for a long time | parked, or at <!--=link.wait_opening_mm-->60<!--/--> mm or less |

<!-- source: times: dev/tests/expected.json, simulated with a supply limit of 1 A. Torque: mechanical/link/calc.py, CAM AND GRIP -->

The arms swing, so the fingertips rise by about 2 mm and then drop by about 21 mm when the hand opens. Start higher over a table. The robot programs do this for you when you use the functions in [software](../../software/README.md).

## Why it is made this way

The two hard wishes were no play and an open hand that needs no power. A cam gives both: the springs hold the rollers on one wall, and a piece of circle makes the parking place. It needs no gears after the motor, and the force curve can be chosen by the shape of the groove. The price for it: the disc must be milled well. The groove is ordered 13.10 mm wide, with +0.05 and nothing below.

| What we looked at | Why it is out |
|---|---|
| Arms with gear teeth | only a few teeth in contact, so more play and high tooth load |
| Rack with rollers | needs a custom spring, too heavy |
| Crosshead on a screw | the springs came out too weak, too soft |
| Crank | grip only 34 to 60 N, uneven over the opening |

<!-- source: docs/studies/bodies.md, L1 to L4 -->

## Limits, and what gives way first

- **First: the glued pins of the outer arms, in a grip that lasts for hours.** The first millimeter of plastic round these pins sees 5.9 MPa across the layers at 70 N. We allow 5 for a long load, the plastic bends for good at about 20. If the glue lets go at one side, the stress falls to 4.2 MPa, so a small crack should stop. To stay inside our limit in a grip of many hours, ask for 45 N or less on parts up to 100 mm and for 35 N or less on wider ones. A grip of some minutes may have 100 N. Look at these eight holes after the first long grips.
- **One finger alone is the bad case.** If only one finger touches, it takes the whole torque. Up to about 85 N it stays inside our limit. Then the plastic round the three brass inserts of the motor plate is at 16 MPa. With all that the motor can give, a side screw of the foot and the front bearing of the arm are over their limits, too. So touch with 30 N or less, and press harder only when the part stands free between both fingers.
- **Do not press against one finger for a long time.** The same glued pins reach our limit for a long load at about 60 N with the hand closed and at about 35 N wide open.
- **From the side:** at most 50 N at a fingertip, at every opening. The first place reaches our limit at about 75 N. Right beside the glued rings of the motor plate the stress is higher. With the hand nearly wide open, 50 N are 15 to 25 % over the limit there. At about <!--=fea.link_yield_side_N-->125<!--/--> N the back shell begins to bend for good in this small place. Set the lowest force limit that the robot offers, see [SAFETY.md](../../SAFETY.md#on-the-robot). At 150 N a shell can crack.
- **The ends of the grooves** hold small rubber strips. They are stops for an accident, not for daily work. At full speed the stop pushes on each roller with 420 to 450 N, more than its rating of 400 N. At the open end the wall of the groove pushes as well, together up to about 800 N. The back shell then sees more than its yield point beside the screws of the motor plate and can crack.
- **The spring shelf of each inner arm** is loaded day and night, also when the hand rests. It is inside our limit now, but only 1 mm beside its corner the stress is 19 % over it. Look at this corner in the first weeks.
- **The front bearing of each inner arm** gets tilted by the arm. At 100 N per finger one of its balls is about 4 % over its rating by our estimate. If a fingertip gets more play after a while, look at this bearing first.
- **Chips.** The rim guard, a soft strip over the disc, keeps most of them off the cam. Work with the fingers down where you can.
- **Fingertips get caught beside the middle post of the body.** The gap to each inner arm is more than 25 mm wide when the hand is open and about 1.5 mm when it is closed. The arm presses there with about three times the force at the pads.
- **A powered open hand is a trap.** If 24 V is on and the motor driver dies, an open hand that is not parked snaps shut in about <!--=link.snap_time_s-->0.18<!--/--> s. Nothing stops that. Keep your hands out. When the robot switches 24 V off, the board brakes the motor and the hand closes slowly, in <!--=link.shut_off_s-->0.49<!--/--> to <!--=link.shut_time_s-->0.73<!--/--> s.

<!-- source: mechanical/link/calc.py TIME, POWER LOSS, CRASH; mechanical/link/DESIGN.md, Strength of the body; dev/simulation/fea/olga/results/link.md -->

## How to change it

Print the Trial Cam, a [bench tool](../../mechanical/link/BUILD.md#print-these-bench-tools-first), before you order one in metal. It is good for the movement only: no springs, at most 0.3 N m.

| You want | Change this in [params.py](../../mechanical/link/params.py) |
|---|---|
| other arm length | `R` |
| more or less grip from the motor | `F_AIM`, then search a new groove with `camsearch.py` |
| longer or shorter parking place | `PARK` |
| other roller or groove | `ROLL_R`, `GROOVE_W` |
| other spring | `SPR`, `SPR_IN`, `SPR_OUT` |

Then make everything new in [the order of the tools page](../../dev/tools/README.md#the-order). For this drive there are three more checks, from the top folder of the project:

- `python mechanical/link/assembly.py` checks that the hand can still be put together.
- `python mechanical/link/arm_fem.py inner` and `python mechanical/link/fem_body.py body` calculate the strength again.

How to set up the CAD tools: [mechanical/cadkit/README.md](../../mechanical/cadkit/README.md).
