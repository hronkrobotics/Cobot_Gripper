# The drive of OLGA Rail

> **Status: CAD and design complete, initial prototyping underway.** Every force, time and play on this page is calculated.

One small gear on the motor stands between two toothed bars. It pushes one to the left and one to the right. Each bar carries a finger, and each finger slides on its own steel rail.

| | |
|---|---|
| Opening | 0 to <!--=rail.opening_mm-->140<!--/--> mm, straight, always the same height |
| Grip force without a time limit, per finger | <!--=rail.grip_always_low_N-->62<!--/--> N closed to <!--=rail.grip_always_high_N-->80<!--/--> N open |
| Springs alone, per finger | <!--=rail.springs_closed_N-->22<!--/--> N closed, <!--=rail.springs_open_N-->55<!--/--> N open |
| Play at a fingertip | <!--=rail.play_mm-->0.02<!--/--> mm |
| Open hand | needs motor power to stay open |

[How it works](README.md) · [Build it](../../mechanical/rail/BUILD.md) · [Every detail of the design](../../mechanical/rail/DESIGN.md) · [Body and foot](body_and_foot.md)

![OLGA Rail without its body: two fingers on black metal jaws, steel rails with bright ball bearing blocks at the sides, the motor below and the green board under it](../img/rail_inside.jpg)

## How it works

```mermaid
flowchart LR
  motor[Motor] --> hub[Hub]
  hub --> gear[Gear]
  gear --> racks[Two racks]
  racks --> jaws[Two jaws]
  springs[Nested springs] -->|pull closed| jaws
  blocks[Blocks on rails] -->|guide| jaws
  jaws --> fingers[Fingers]
```

The force goes from the motor along the top line to the fingers. The springs pull the jaws together all the time. Rails and blocks only guide, they do not push.

![The motor of OLGA Rail standing upright with a small gear on top, between two toothed racks](../img/rail_pinion.jpg)

- **Gear.** It has 24 teeth and is glued to a hub on the motor. Shops call such a small gear a pinion.
- **Two racks.** A rack is a straight bar with teeth, here 78 mm long. The gear stands between the two. When it turns, the racks move in opposite directions by exactly the same way. So the hand always closes in the middle.
- **Jaw.** One milled aluminum part for each side. It carries the rack, the finger and two blocks.
- **Rails and blocks.** The blocks run on balls along two steel rails, 150 mm long. Each jaw has its own rail and two blocks, 40 mm apart. The distance keeps the finger upright.
- **Two equal halves.** The front half with the right jaw is the same as the rear half with the left jaw, turned by half a turn. You make each part twice and learn each step once.

<!-- source: mechanical/rail/params.py RACK_L, RP, STROKE; mechanical/rail/DESIGN.md -->

### Two springs in one

![OLGA Rail cut along one spring pair: a thin spring inside a thicker one runs across the whole head, below it the gear, the motor and the board](../img/rail_springs_cut.jpg)

Each jaw has a thin spring inside a thicker one. Together they need less room and see less stress than two springs side by side. If one breaks, the other still pulls: 6 N or 16 N per finger are left when the hand is closed.

<!-- source: mechanical/rail/calc.py, SPRINGS -->

## The formulas that matter

**Opening.** One turn of the gear moves each rack by the length of its pitch circle. The pitch radius is 12 mm, and both jaws move:

opening = 2 x 12 mm x angle in radians. For 140 mm that is 140 / 24 = 5.83 radians, or <!--=rail.motor_turn_deg-->334<!--/--> degrees. Less than one turn, so the motor always knows where the jaws are.

**Grip force.** One finger presses with

```
F = 1000 x T x 0.95 / 24 + S - 1.5

T     motor torque in N m
24    two times the pitch radius in mm, because two racks share the torque
S     what the springs add, in N
0.95  is the share that is left after friction in the teeth
1.5   friction of the blocks, in N
```

Example, closed, with the torque that the motor may hold without a time limit:

- T is <!--=rail.torque_always_Nm-->1.05<!--/--> N m, S is 21.8 N.
- The motor gives 1050 x 0.95 / 24 = 41.6 N.
- All together 41.6 + 21.8 - 1.5 = 62 N. The robot software counts friction in a slightly different way and says <!--=rail.grip_always_0_N-->62<!--/--> N.

**Spring force.** Force grows evenly with the way. The pair gives 21.8 N closed and 0.277 + 0.200 = 0.477 N more for each millimeter that the jaw moves. A jaw moves 70 mm, so open it is 21.8 + 0.477 x 70 = 55.2 N.

**Play.** Teeth need a little air between them, or they jam. One shim, a thin metal washer of 0.1 mm behind the blocks, takes 0.07 mm of play out of the teeth. Without springs a fingertip still has <!--=rail.play_no_springs_mm-->0.27<!--/--> mm of play. The springs hide it: they press the teeth on one side only. A grip presses on the same side. So the finger does not jump when it starts to grip, and only <!--=rail.play_mm-->0.02<!--/--> mm are left, at most about <!--=rail.play_high_mm-->0.04<!--/--> mm.

This holds as long as nobody pulls a finger outward harder than the springs: <!--=rail.springs_closed_N-->22<!--/--> N closed, <!--=rail.springs_open_N-->55<!--/--> N open.

<!-- source: mechanical/rail/calc.py, PAD FORCE, PLAY, SETTING THE GEAR PLAY -->

## Grip force over the opening

Force per finger in N, motor and springs together:

| Opening | No time limit | For a short time |
|---|---|---|
| closed | <!--=rail.grip_always_0_N-->62<!--/--> | <!--=rail.grip_short_0_N-->97<!--/--> |
| 40 mm | <!--=rail.grip_always_40_N-->71<!--/--> | <!--=rail.grip_short_40_N-->97<!--/--> |
| 70 mm | <!--=rail.grip_always_70_N-->78<!--/--> | <!--=rail.grip_short_70_N-->97<!--/--> |
| 100 mm | <!--=rail.grip_always_100_N-->80<!--/--> | <!--=rail.grip_short_100_N-->96<!--/--> |
| 140 mm | <!--=rail.grip_always_140_N-->80<!--/--> | <!--=rail.grip_short_140_N-->96<!--/--> |

"For a short time" means about one minute. Then the firmware lowers the force slowly. The full motor torque of 2.43 N m is allowed for <!--=rail.torque_short_s-->45<!--/--> seconds on a warm motor. The firmware stops at 100 N, because the hard finger is made for that. The drive alone could press <!--=rail.grip_motor_low_N-->116<!--/--> to <!--=rail.grip_motor_high_N-->150<!--/--> N.

## Key numbers

| | |
|---|---|
| Motor | CubeMars AK45-10, upright in line with the robot wrist |
| Full stroke with our firmware | opens in <!--=rail.open_time_s-->0.7<!--/--> s, closes in <!--=rail.close_time_s-->1.4<!--/--> s |
| Pulling the hand open | 0.59 N m closed to 1.43 N m wide open |
| Wait open for a long time | <!--=rail.wait_opening_mm-->90<!--/--> mm or less; 60 mm or less in a fast picking cycle |
| Fingertip gives way under 50 N grip | <!--=rail.give_grip_50N_mm-->0.21<!--/--> mm |
| Fingertip gives way under 50 N from the side, open | <!--=rail.give_side_50N_mm-->1.2<!--/--> mm |
| Springs | change both pairs after 400,000 full strokes |

<!-- source: times: dev/tests/expected.json, simulated with a supply limit of 1 A. mechanical/rail/calc.py, PAD FORCE, HEAT; mechanical/rail/DESIGN.md for the springs -->

## Why it is made this way

The goal was a straight movement without the feeling of a loose drawer. Ball bearing rails take the side load, one gear keeps both jaws in step, and springs take the play out.

| What we looked at | Why it is out |
|---|---|
| Screw or worm gear | you cannot feel the grip force through it |
| Belt or steel bands | a belt stretches, thin bands are easy to damage |
| NEMA 17 stepper motor | cheaper, but about 300 g heavier, half as fast, poor feeling for the force |
| Two springs side by side | about 200,000 strokes on paper, and more torque to hold open |
| Jaw bent from sheet metal | an open slot in the body, and less stiff |
| Jaw glued from four parts | more work and more places to get it wrong |

<!-- source: docs/studies/drives.md, docs/studies/bodies.md, mechanical/rail/DESIGN.md -->

## Limits, and what gives way first

- **First: the jaw and the printed finger.** When one finger alone takes the whole motor, the jaw reaches our limit at about 175 N. The finger reaches it at about 208 N, and nothing bends for good yet. 208 N is what the firmware allows. That is about <!--=rail.one_finger_low_Nm-->1.23<!--/--> N m when open. So touch a part with 30 N or less, and press harder only when both fingers touch.
- **Stress in the jaw.** 100 N from the side give 93 MPa, one finger alone with 208 N gives 151. We allow 130, and the metal starts to bend for good at 276. That would take about 370 N on one finger. The motor can do that without the torque limit in the firmware, so test the limit.
- **From the side:** at most 50 N at a fingertip in normal work. The plastic at the side window bends for good at about <!--=fea.rail_yield_side_N-->165<!--/--> N, and the inserts behind the rails may give way at about 135 N. So set the collision limit of the robot to the lowest force that it offers.
- **The ends of the stroke** have rubber stops. Move slowly in the last 5 mm: 30 rpm and 2.4 N m at most. A hand without fingers hits the closed stop harder, because the springs push too: 280 N with 2.4 N m. The wall behind it is inside our limit up to about 235 N, that is 1.8 N m at 30 rpm. Our firmware lets go when the hand closes on nothing, then the stop gets 24 to 116 N in the simulation. Your own program for a hand without fingers: 1.8 N m at most, better 1.5.
- **It cannot park.** At 140 mm the motor has to work against the springs and gets warm. Wait at <!--=rail.wait_opening_mm-->90<!--/--> mm or less. The end walls are inside our limit for hours at every opening, with about 20 % to spare. Warm plastic creeps faster, so look at them now and then.
- **An empty hand closes softly.** The pads meet first, then the rubber stops take a part of the force. So the pads press with less than the springs give.
- **Dirt.** A thin plate, the deck, closes the channel between the jaws. Chips can still get in at the ends. Work with the fingers down, wipe, and blow outward.
- **A powered open hand is a trap.** If 24 V is on and the motor driver dies, an open hand snaps shut in about <!--=rail.snap_time_s-->0.26<!--/--> s. Nothing stops that. Keep your hands out. When the robot switches 24 V off, the board brakes the motor and the hand closes slowly, in <!--=rail.shut_off_s-->0.82<!--/--> to <!--=rail.shut_time_s-->1.22<!--/--> s.

<!-- source: mechanical/rail/calc.py ONE FINGER ALONE, STRESS, POWER LOST; mechanical/rail/DESIGN.md; dev/simulation/fea/olga/results/rail.md -->

## How to change it

| You want | Change this in [params.py](../../mechanical/rail/params.py) |
|---|---|
| other stroke | `STROKE`; rails, racks, springs and body have to grow with it |
| more grip, slower hand | `RP`, a smaller gear |
| other springs | `SPR` |
| more or less tooth play in the drawing | `SHIM` |

On a real hand you set the tooth play with the shims, not in the CAD. Do it before the springs go in. The [building guide](../../mechanical/rail/BUILD.md) shows how.

Then make everything new in [the order of the tools page](../../dev/tools/README.md#the-order). When the jaw or the shells changed, start with the three strength runs that stand there before step 1: the calculation takes its stiffness from them.

How to set up the CAD tools: [mechanical/cadkit/README.md](../../mechanical/cadkit/README.md).
