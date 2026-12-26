Study from December 2026. The final design differs, see [decisions](../decisions.md).

# Seven bodies

First the motor and the electronics box stood behind the hand, see [drives](drives.md). Then the rule changed: motor, drive, springs and board go into one closed body. Seven complete hands were drawn, four with swinging arms (L1 to L4) and three with jaws on rails (R1 to R3). All use the AK45-10 motor, the same fingers and a plate that stays on the robot.

Nothing was built. All numbers are calculated. Prices of metal parts are guesses, no quote was asked.

## Hands with arms

| | L1 screw | L2 racks | L3 crank | **L4 cam disc** | Final OLGA Link |
|---|---|---|---|---|---|
| Robot to fingertip, closed, mm | 231.8 | 234.3 | 218.8 | 228.0 | <!--=link.tip_closed_mm-->230.8<!--/--> |
| Depth, mm | 69.5 | 64 | 66 | 72 | <!--=link.depth_mm-->72<!--/--> |
| Width closed, mm | 139 | 140 | 140 | 123 | <!--=link.width_closed_mm-->119<!--/--> |
| Mass with fingers, kg | 1.29 | 1.34 | 1.21 | 1.27 | <!--=link.mass_kg-->1.29<!--/--> |
| Grip at 1.5 N m, weakest opening, N | 86 | 76 | 56 | 80 | the final motor limit is <!--=link.torque_always_Nm-->1.25<!--/--> N m |
| Grip without power, closed, N | 25 to 30 | 25 | 23 | 26 | <!--=link.springs_closed_N-->29<!--/--> |
| Play at one fingertip, springs pressing, mm | not given | 0.14 | 0.22 (before the springs help) | 0.055 | <!--=link.play_mm-->0.05<!--/--> |
| Fingertip gives at 50 N, mm | 1.6 to 2.3 | 0.53 | 0.64 | 0.35 to 0.52 | <!--=link.give_grip_50N_mm-->0.67<!--/--> |
| Motor turn, degrees | 813 | 278 | 181.5 | 285 | about <!--=link.motor_turn_deg-->262<!--/-->, plus the parking place |

### L1, a screw

![L1: a screw on the motor axis pulls a block down a short rail, two bars turn the arms](img/body_L1.jpg)

A Tr8x8 screw on the motor axis pulls a printed block down a short rail. Two bars turn the arms. One spring on the screw axis closes the hand and hides the play of nut and gearbox.
**Good:** strong grip, the drive comes out as one unit from below. **Weak:** the softest of the four, and the motor needs more than two turns, so an extra angle sensor must tell which turn it is.

### L2, two racks on short rails

![L2: a gear on the motor moves two racks in opposite directions, a roller on each arm runs between two steel jaws](img/body_L2.jpg)

A gear moves two racks in opposite directions. Each rack sits on a short rail and pushes a roller at the end of an arm. Opening and motor angle are exactly proportional.
**Good:** the same force at every opening. **Weak:** the springs between the arms are overloaded (Goodman 0.90, 1 is the limit for endless life) and must be made to order. It is also the heaviest of the four, 40 g over the limit of 1.3 kg.

### L3, a crank

![L3: a crank on the motor pushes and pulls the inner arms with two short rods](img/body_L3.jpg)

A crank on the motor pushes and pulls the two inner arms with two rods on ball studs.
**Good:** fewest parts, shortest and lightest. **Weak:** weakest grip. Fully open it is almost at a dead center: without power only about 8 N close there, and the rods could see over 1000 N. Rods and motor can be seen from the side, and dust gets in.

### L4, a cam disc

![L4: a flat disc with two spiral grooves turns in front of the motor, a roller of each arm runs in one groove](img/body_L4.jpg)

The motor lies across the palm. A flat disc with two spiral grooves is screwed onto it. A small ball bearing on each inner arm runs in one groove. No rail, screw, belt, rod or tooth.
**Good:** narrowest, least play, and the groove can be shaped to fit the springs. **Weak:** the disc is a demanding part from 7075 aluminum, and near full opening the groove is steep.
**This one became OLGA Link.** What changed afterwards: flat Robot Plate with four M4 screws from the sides and glued Foot Strips, new grooves with a parking place at the open end, other springs (<!--=link.springs_closed_N-->29<!--/-->, <!--=link.springs_half_N-->38<!--/--> and <!--=link.springs_open_N-->49<!--/--> N), and a motor limit of <!--=link.torque_always_Nm-->1.25<!--/--> N m so that the plastic stays cool enough.

## Hands with rails

| | R1 spine | **R2 shortest** | R3 round shoulders | Final OLGA Rail |
|---|---|---|---|---|
| Robot to fingertip, mm | 184.4 | 170 | 182.7 | <!--=rail.tip_closed_mm-->168.5<!--/--> |
| Depth, mm | 69.2 | 70.4 | 65 | <!--=rail.depth_mm-->72<!--/--> |
| Width closed, mm | 168 | 168 | 161 | <!--=rail.width_closed_mm-->160<!--/--> |
| Mass with fingers, kg | 1.42 | 1.30 | 1.29 | <!--=rail.mass_kg-->1.40<!--/--> |
| Grip at 1.5 N m, closed, N | 83 | 83 | 83, the printed jaw allows no more | the final motor limit is <!--=rail.torque_always_Nm-->1.05<!--/--> N m |
| Grip without power, closed, N | 25 | 25.5 | not given | <!--=rail.springs_closed_N-->22<!--/--> |
| Play at one fingertip, springs pressing, mm | 0.04 | 0.04 | not given | <!--=rail.play_mm-->0.02<!--/--> |
| Fingertip gives at 50 N, without the finger, mm | 0.14 | 0.21 | not given | <!--=rail.give_grip_50N_mm-->0.21<!--/--> |
| Motor turn, degrees | 334 | 334 | 334 | about <!--=rail.motor_turn_deg-->334<!--/--> |

All three have the same drive: a gear with 24 teeth on the motor and two racks, one for each jaw.

### R1, rails on a spine

![R1: both rails sit back to back on one printed spine, three springs per jaw beside the racks](img/body_R1.jpg)

Both rails sit back to back on one upright printed spine. The whole drive can be tried on the bench before the shell goes on.
**Good:** stiffest, one jaw part used twice. **Weak:** heaviest, and holding it fully open takes 2.0 N m.

### R2, the shortest

![R2: each jaw hangs on its own rail, the rails are screwed to the inside of the front and back shell](img/body_R2.jpg)

Each jaw has its own rail, screwed to the inside of the front or the back shell. The shells are the frame. The motor slides out from below.
**Good:** shortest, no base plate, and the rails stiffen the plastic. **Weak:** a later calculation of the shells found the walls behind the racks and the ends of the body too thin for a knock from the side.
**This one became OLGA Rail.** What changed afterwards: thicker walls and solid cheeks behind the racks, the calm round outline of R3, a jaw from metal, a thin metal deck that keeps chips off the gear, other springs (<!--=rail.springs_closed_N-->22<!--/-->, <!--=rail.springs_half_N-->38<!--/--> and <!--=rail.springs_open_N-->55<!--/--> N), and four M4 screws from the sides with glued Foot Strips.

### R3, round shoulders

![R3: the rails stand on edge in the cheeks of the body, springs sit inside the jaws](img/body_R3.jpg)

The rails stand on edge in the cheeks, the springs hide inside the jaws, and the body has large round shoulders. The hand is its own twin: turn it by half a turn and every part fits again.
**Good:** slimmest, and it had the calmest shape. **Weak:** soft from the side (about 0.64 mm for 10 N), and springs that wear out early. The first jaw, all printed, reached 61 MPa at only 50 N. That is why the final hand has metal jaws.

## What the final hands took from the others

- Springs inside the arm pair, where they need no room in the body (L2, L4).
- Screws from the side into the edge of a plate that stays on the robot. All seven had them, with three to eight screws. The final hands have four.
- The board comes out without opening the drive (L4 through a rear door, R2 from below).
- A metal jaw, because R3 showed that a printed one is too weak.
