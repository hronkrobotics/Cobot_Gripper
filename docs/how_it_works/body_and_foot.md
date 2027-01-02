# Body and foot

> **Status: CAD and design complete, initial prototyping underway.** Every stress and temperature on this page is calculated.

The printed body is the frame of the hand. There is no metal frame inside. Two printed pieces hold the motor, the bearings or rails, and the board: a front and a back half in OLGA Link and OLGA Rail, a body with a crown on top in OLGA Iris. The foot at the bottom sits on a metal plate that stays on the robot.

| | OLGA Link | OLGA Rail | OLGA Iris |
|---|---|---|---|
| Width at the shoulders | <!--=link.width_closed_mm-->119<!--/--> mm | <!--=rail.width_closed_mm-->160<!--/--> mm | <!--=iris.width_closed_mm-->147<!--/--> mm |
| Depth | <!--=link.depth_mm-->72<!--/--> mm | <!--=rail.depth_mm-->72<!--/--> mm | 140 mm |
| Foot | 80 mm wide, flat sides | the same | the same |
| Printed pieces, fingers included | <!--=link.printed_pieces-->27<!--/--> | <!--=rail.printed_pieces-->19<!--/--> | <!--=iris.printed_pieces-->17<!--/--> |
| Metal pieces made to order | <!--=link.metal_pieces-->9<!--/--> | <!--=rail.metal_pieces-->10<!--/--> | <!--=iris.metal_pieces-->7<!--/--> |

[How it works](README.md) · [Print the parts](../../mechanical/PRINT.md) · [Order the metal parts](../../mechanical/ORDER_METAL.md) · [Drive of Link](drive_link.md) · [Drive of Rail](drive_rail.md) · [Drive of Iris](drive_iris.md)

![Two hands cut open: OLGA Link on the left, OLGA Rail on the right, each with the motor in the middle of the body and the board in the foot](../img/body_cuts.jpg)

The motor sits in the middle, not in a box beside the hand. In Link it lies across, because the cam disc needs the space in front of it. In Rail and Iris it stands upright under the gear. The board always lies in the foot. OLGA Iris cut open is on [its own page](drive_iris.md).

## How the force travels to the robot

```mermaid
flowchart LR
  tip[Fingertip] --> finger[Finger]
  finger --> seat[Knuckle or jaw]
  seat --> guide[Arms or rails]
  guide --> shell[Printed shells]
  shell --> foot[Foot with strips]
  foot --> plate[Robot plate]
  plate --> flange[Robot flange]
```

Read it from left to right. Every push at the fingertip has to pass all these parts. The narrow place is the foot: a long hand works on it like a crowbar.

Two kinds of load behave differently:

- **Grip.** The fingers press against each other. The force closes inside the hand. The shells bend a little and the foot feels nothing.
- **Push from outside.** The whole push goes down to the foot, and gets a long lever on the way. Example: 50 N sideways at a closed fingertip of Link, <!--=link.tip_closed_mm-->230.8<!--/--> mm above the flange, gives 50 x 0.2308 = 11.5 N m at the flange. That is why a side push is the bad case, and why we say 50 N at most.

The CR3 robot allows 2.35 N m of bending at its flange when it holds a load still. A crash gives more. Set the collision limit of the robot to the lowest force that it offers, [SAFETY.md](../../SAFETY.md#on-the-robot) says where. For other robots read the manual.

<!-- source: CR3 limit from dev/simulation/mujoco/README.md, Load on the robot -->

## Shells and the way the layers lie

![The printed body of OLGA Link alone: rear shell with its door, and the front shell behind it](../img/link_shells.jpg)

A printed part is strong along its layers and weak across them, like wood. We calculate with half the strength across. So both halves of OLGA Link and OLGA Rail are printed lying on their flat outside, front or rear. The layers then stand like the pages of a book from front to rear. The grip force bends the shells within the pages and does not peel them apart. Body and crown of OLGA Iris are printed upside down, with layers that lie across the hand. Its three pivots press outward, and that force stays within the layers. A push from the side bends the foot and pulls at the layers, so there we count half the strength.

- **Material:** PET-CF, a stiff plastic with short carbon fibers. 0.4 mm nozzle, 0.2 mm layers.
- **What we allow:** 16 MPa along the layers and 8 MPa across for a short load, 10 and 5 for a load that stays. The plastic yields, that means it bends for good, at about 40 MPa along the layers.
- **Heat:** the plastic gets soft above about 70 °C. So 60 °C is the limit at the motor.
- **To get in:** Link has a door in the rear for board and motor. In Rail and Iris the motor unit and the board come out through the foot.

<!-- source: mechanical/link/DESIGN.md and mechanical/rail/DESIGN.md, Strength of the body; mechanical/cadkit/PRINTING.md -->

## Where metal is, and why there

![Metal parts of OLGA Link on the left and of OLGA Rail on the right](../img/body_metal.jpg)

Plastic under a tight screw slowly flows away, and the screw gets loose. That is called creep. It is faster when the plastic is warm. So metal goes where screws are tight, where it is hot, or where a small area carries a lot.

| Metal part | Where | Why metal |
|---|---|---|
| Motor plate, 3 mm aluminum | between motor and shells | the warmest place; does not creep, spreads the heat |
| Lever plates, Link | on the inner arms | carry the roller and the pivot pin, small areas with high force |
| Cam disc, Link | on the motor | the rollers would mark plastic |
| Jaws, Rail | under the fingers | carry rack, blocks and finger in one stiff piece |
| Hub, Rail and Iris | between motor and gear | centers the gear on the motor |
| Hexagon sleeves of steel, Iris | in every pivot and every finger | the printed arm is clamped between them, and the soft finger sleeve sits on one |
| Foot strips, 3 mm aluminum | glued flush into the outside of the foot, one at each side screw | the head of the screw sits in metal and spreads its load over the wall |
| Robot plate, 8 mm aluminum | on the robot flange | takes the four M6 screws of the robot; stays there when you take the hand off |

The foot strips and the robot plate are the same for all three hands. In the calculation for Rail, a strip brings the stress round one screw from about 40 down to about 5 MPa, with 211 N on the screw.

<!-- source: mechanical/common/olga_shared.py STRIP; mechanical/rail/shots/fem_local_foot.json -->

## Screws and inserts

Most screws in printed parts turn in brass inserts. You press these into the plastic with a soldering iron. A screw straight in plastic wears out after a few times. The fingers are different: their screws go into a steel nut on OLGA Link, into the aluminum jaw on OLGA Rail and into the steel sleeve on OLGA Iris.

| Where | Screw | Tighten to |
|---|---|---|
| Robot plate on the robot | 4 x M6 x 10 | 5 N m, crosswise |
| Hand on the robot plate | 4 x M4 x 10 countersunk, from the sides | 1.0 N m, crosswise |
| Motor on its plate | 3 x M2.5 x 8 | 0.25 N m, not more |
| Cam or hub on the motor | 3 x M2.5 x 8 | 0.45 N m |
| Finger, Link and Rail | M5 x 16 | 0.55 N m, not more |
| Arms of OLGA Iris | M6 x 12 countersunk | 0.5 N m |
| Crown of OLGA Iris | 3 x M4 x 35 countersunk | 0.5 N m |

<!-- source: mechanical/link/steps.json, mechanical/rail/steps.json, mechanical/iris/steps.json; side screws after the decision for the foot strips: 1.0 N m -->

- **Tighten the side screws, the motor plate and the fingers again** after one day and after one week. Plastic settles.
- **The motor screws have only about 1.6 mm of thread** in the motor. Never use longer ones: they would run into the inside of the motor. Never use more torque.
- **Measure the threads in your robot flange** before you screw. The M6 screws go in by 6.3 mm, so the threads must be 7 mm deep or more. CR3, UR3e and UR5e have 8 mm by their manuals. An older UR5 (CB3) has only 6 mm: grind the four screws to 9 mm for it.

UR20 and UR30 have a bigger flange. They need the adapter from [mechanical/options](../../mechanical/options/README.md).

## Where the heat goes

```mermaid
flowchart LR
  motor[Motor] --> plate[Motor plate]
  plate --> shell[Printed shell]
  shell --> room[Air in the room]
```

Heat has one way out, and the plastic shell is the slow part of it. A motor that holds a part turns all its power into heat.

Example for Link: 1.25 N m needs about 4.2 W. The motor then stays at about 50 °C in a room of 25 °C. With 2.43 N m it is 13.7 W, and the motor would pass 60 °C after about 16 minutes. We have only guessed how well the heat leaves, so the firmware uses careful limits: <!--=link.torque_always_Nm-->1.25<!--/--> N m for Link and <!--=rail.torque_always_Nm-->1.05<!--/--> N m for Rail and <!--=iris.torque_always_Nm-->1.10<!--/--> N m for Iris when there is no time limit.

The motor measures its own temperature and the firmware listens to that first. To see how warm it really gets, hold a part for an hour and write down the temperature: 50 N on OLGA Rail, 45 N on OLGA Link, 20 N on OLGA Iris. The [test plan](../../dev/tests/README.md) has a sheet for this, T17.

<!-- source: mechanical/link/calc.py HEAT, mechanical/rail/calc.py HEAT, mechanical/iris/calc.py HEAT -->

## Limits, and what breaks first

For a short time the bodies of OLGA Link and OLGA Rail stay inside our limit with 100 N of grip and with 50 N from the side at one fingertip, at every opening. This is read a little away from sharp corners, 2 mm on Link and 1 mm on Rail. Right beside the glued rings of the motor plate the back shell of Link sees more, 50 N from the side are 15 % over the limit there.

- **Look at the foot round the side screws** after every crash. White marks or a crack mean: print a new shell. In the calculation for Link other places go first in a crash from the side: the front shell inside, in the corner between its shoulder screw and the bearing beside it, then the back shell beside the screws of the motor plate and the inner arms. Look there, too.
- **The back shell of Link beside the screws of the motor plate** goes first when one finger alone gets the whole force, or when the hand runs into its end stops at full speed.
- **The shells of Rail behind the rubber stops** come next, when both jaws hit the stops at full speed. The firmware slows down before the ends.
- **Heat** makes everything weaker. Do not leave the hand in a hot car or on a heated bed.

## Why it is made this way

An earlier design had the motor behind a base plate and a box for the board beside it. It worked on paper, but it was wide, it had more parts, and it was not one shape. It went out. Now the motor sits in the middle and the shells are the frame, so one part does three jobs: hold, cover and cool.

We also thought about a thicker foot. That would have broken the flat sides that the camera bracket needs. The metal strips do the same job without any extra width.

<!-- source: docs/studies/drives.md, block_layout.jpg -->

## How to change it

| You want | File and value |
|---|---|
| thicker walls, Link | `WALL` and `SKIN` in [mechanical/link/params_body.py](../../mechanical/link/params_body.py) |
| other outline, Link | `SH_X`, `FLARE`, `TOP_Z` in the same file |
| thicker walls or other outline, Rail | [mechanical/rail/params_body.py](../../mechanical/rail/params_body.py) |
| body, crown and pivots, Iris | [mechanical/iris/params_body.py](../../mechanical/iris/params_body.py) |
| foot, robot plate, strips, screws, for all three hands | [mechanical/common/olga_shared.py](../../mechanical/common/olga_shared.py) |

Then make everything new in [the order of the tools page](../../dev/tools/README.md#the-order), after a change of the shared file for all three hands. Calculate the strength again, too: `python mechanical/link/fem_body.py body`, for Rail `python mechanical/rail/fem_body.py side 140`, for Iris `python dev/simulation/fea/olga/iris.py`.
