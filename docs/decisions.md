# Why OLGA is made the way it is

> **Status: CAD and design complete, initial prototyping underway.** Every number on this page is calculated or comes from a maker page. "In the study" marks a number from an early comparison. It was good enough to choose with, but it is not the final design.

This page is for you if you look at OLGA and ask "why not simply...". Each section gives the question, the numbers that decided, the price we pay, and what would change our mind.

[Safety](../SAFETY.md) · [Drive of OLGA Link](how_it_works/drive_link.md) · [Drive of OLGA Rail](how_it_works/drive_rail.md) · [Drive of OLGA Iris](how_it_works/drive_iris.md) · [Electronics](how_it_works/electronics_and_power.md) · [Parts and prices](../bom/README.md) · [Results](results/README.md) · [Report (PDF)](report/OLGA_report.pdf)

## The short version

| Why not simply... | Answer |
|---|---|
| [use a stepper motor?](#1-a-geared-can-motor-not-a-stepper) | It is cheaper and has no more play. But it cannot feel the part, and it is slower and heavier |
| [buy gears without play?](#2-springs-hide-the-play) | The closing springs press the drive to one side, so most of the play never shows |
| [use the same drive in every hand?](#3-a-drive-for-each-hand) | Rack and gear fit a wide, flat hand. A cam disc fits a slim one. One gear with three arms fits a round one |
| [put the motor in a box outside?](#4-everything-in-one-body) | It is easier to build, but it hits the bin wall |
| [print everything, or mill everything?](#5-printed-shells-metal-where-it-counts) | Plastic is strong enough for the shells. At a few places it is not |
| [stop where you are when the power goes?](#6-springs-close-the-hand-a-brake-slows-it) | Then a held part may fall. Springs keep holding it |
| [use small surface parts on the board?](#7-one-board-for-all-hands) | You could not build it on perfboard |
| [let the fingers wrap around the part?](#8-no-finger-that-wraps-around-the-part) | It needs another drive, and we read active patents on it |
| [slide on round rods?](#9-steel-rails-not-rods) | Three times the weight, and a body about 290 mm wide |
| [build the camera in?](#10-the-camera-is-an-add-on) | Not everybody needs one, and it is the first thing to hit something |
| [bolt the hand straight to the robot?](#11-a-plate-stays-on-the-robot) | The motor and the board would cover the bolts |
| [make it simpler to build?](#12-made-to-be-built-by-somebody-else) | We tried at every part. Section 12 shows the rules, and what is still hard |
| [keep changing it?](#13-the-last-changes-before-the-first-hand) | The last strength run and the finger screws did change it. More answers now need a real hand |

The biggest guesses are the prices of the metal parts, the strength of the print across its layers, and the brake. The full list is [at the end](#what-is-still-a-guess).

## 1. A geared CAN motor, not a stepper

**The question.** A NEMA 17 stepper costs little and every 3D printer has one. Why pay for a CubeMars AK45-10? That is a flat brushless motor with a 10:1 gear, an angle sensor and a driver inside. It talks over CAN, a two-wire data bus.

Our first design had the stepper. It turned a screw, and the screw moved printed gear pieces with only a few teeth each. The pads pressed with 35 to 49 N, and one fingertip had about 1.4 mm of play.

<!-- source: bom/first_design/README.md, mechanical/design/DESIGN_SPEC.md, mechanical/design/backlash.json, typical value with clamped pivots -->

![The first design with its cover off: stepper motor at the bottom, a screw, and arms with short toothed pieces](img/why_first_design.jpg)

**What we compared.** One body in the study, drawn for either motor, with hardened steel gears:

| In the study | AK45-10 | NEMA 17 with 10:1 gearbox |
|---|---|---|
| Price of the motor | about C$220 | about C$30 |
| Price of the whole drive | about C$720 | about C$450 |
| Full stroke | 0.5 s | 1.0 s |
| Mass of the hand | 1.45 kg | 1.75 kg |
| Force per finger | 112 N | 100 N |
| Play at a fingertip | 0.09 mm | 0.09 mm |
| Feels the part | yes, from the motor current | poorly, needs a sensor |
| Knows its position at power on | yes, within one turn | no, must home or needs a sensor |

<!-- source: docs/studies/drives.md, section "AK45-10 or NEMA 17?". US$ times usd_cad, rounded to 10 -->

**What won.** The AK45-10. Look at the play: both motors have the same. The few printed teeth were the problem of the first design, not the stepper.

**What it costs.** About C$270 more for the drive, one single maker, and a motor that gets warm. OLGA Link may use <!--=link.torque_always_Nm-->1.25<!--/--> N m all the time, OLGA Rail <!--=rail.torque_always_Nm-->1.05<!--/--> N m. The motor can give more for a short time only.

**What would change our mind.** The motor is no longer sold, or a low price matters more to you than speed and feeling. Then take the geared stepper with the same gear and racks. In the study it needed 1.3 s per stroke.

<!-- source: docs/studies/drives.md, NEMA 17 with gearbox -->

## 2. Springs hide the play

**The question.** Gears, bearings and motors all have play: a small free movement before they push. Why not buy parts without it?

**What we compared.** The play at one fingertip, typical value:

| | OLGA Link | OLGA Rail | OLGA Iris |
|---|---|---|---|
| Springs push | <!--=link.play_mm-->0.05<!--/--> mm | <!--=rail.play_mm-->0.02<!--/--> mm | <!--=iris.play_mm-->0.32<!--/--> mm |
| Without springs | <!--=link.play_no_springs_mm-->0.53<!--/--> mm | <!--=rail.play_no_springs_mm-->0.27<!--/--> mm | <!--=iris.play_no_springs_mm-->0.74<!--/--> mm |

**What won.** The springs that close the hand also press every tooth and roller against one side. This costs nothing extra. A special gear without play was not worth its price. Only the pivots of the arms are outside this trick, so there we glue the ball bearings in. Loose bolts as pivots gave more than a millimeter in the first design.

<!-- source: mechanical/link/calc.py, mechanical/rail/calc.py; docs/studies/pivots.md for loose bolts; docs/studies/drives.md for the gear without play -->

**What it costs.** The play comes back for a moment when the motor takes over from the springs.

- On OLGA Link this happens at a grip of <!--=link.springs_closed_N-->29<!--/--> N when closed, up to <!--=link.springs_open_N-->49<!--/--> N when open. The fingertip then gives a little, once. Stay away from that force for fine work.
- On OLGA Rail the motor crosses the play, but the pad stays pressed on the part.

Play is also not the same as bending. With 50 N of grip a fingertip of OLGA Link moves up to <!--=fea.link_give_grip_50N_mm-->2.17<!--/--> mm, on OLGA Rail <!--=fea.rail_give_grip_50N_mm-->0.21<!--/--> mm. With 50 N from the side it is up to <!--=fea.link_give_side_50N_mm-->1.68<!--/--> mm and <!--=fea.rail_give_side_50N_mm-->1.10<!--/--> mm. OLGA Iris moves <!--=fea.iris_give_grip_50N_mm-->0.95<!--/--> mm in a grip of 50 N and <!--=fea.iris_give_side_50N_mm-->1.61<!--/--> mm from the side. All three hands are soft sideways.

**What would change our mind.** A measured play well above these values. The test plan has a line for it.

## 3. A drive for each hand

**The question.** One hand cannot be best at everything. Two jaws on rails move straight and stay low, but the body is wide. Swinging arms are slim, but the fingertips move on an arc. And two flat fingers push a round part to the middle in one direction only. So there are three hands. How should the motor move each of them?

```mermaid
flowchart LR
    M[Same motor] --> G[Small gear]
    G --> R[Two racks]
    R --> J[Two jaws on rails]
    M --> C[Cam disc]
    C --> L[Two rollers]
    L --> A[Two pairs of arms]
    M --> H[Small gear]
    H --> S[Three toothed sectors]
    S --> F[Three arms]
```

From top to bottom: OLGA Rail, OLGA Link, OLGA Iris. In all three, one turning part moves every finger, so the fingers always meet in the middle.

### OLGA Rail: one gear between two racks

A rack is a straight bar with teeth. We compared 13 drives, five of them are here:

| In the study | Play | Force per finger | Stroke | Price of the drive | Mass |
|---|---|---|---|---|---|
| **Gear and two racks** | 0.10 mm | 120 N | 0.6 s | about C$660 | 1.46 kg |
| Ball screw and rack | 0.06 mm | 107 N | 1.0 s | about C$630 | 1.85 kg |
| Steel bands | 0.03 mm | 100 N | 0.5 s | about C$710 | 1.45 kg |
| Stepper, belt and steel bands | 0.22 mm | 68 N | 0.8 s | about C$310 | 1.41 kg |
| Worm gear | 0.07 mm | 72 N | 2.3 s | about C$740 | 2.04 kg |

<!-- source: docs/studies/drives.md. The worm gear was calculated in the same study, its numbers are only here. US$ of a builder without the motor, times usd_cad, rounded to 10 -->

**What won.** Gear and racks. No single number decided it. When we shook the weights and inputs at random, this family came first in 56 % of the runs, the next one in 11 %. Gear and racks are bought, hardened steel, cheap and easy to replace.

**What it costs.** You set the tooth play yourself with thin shims. Chips must stay out of the teeth.

**What would change our mind.** A steel band that survives a workshop. It had the least play, but a band is easy to damage.

### OLGA Link: a disc with two spiral grooves

A cam is a turning part whose shape pushes something else. Here a flat disc sits on the motor. A small ball bearing on each finger's arm runs in a spiral groove.

At first a rack with long levers won, with the motor behind the hand. When everything had to go into one body, we started again and drew four complete hands:

| In the study | Fingertip above the robot | Width closed | Mass | Grip all the time | Weak point |
|---|---|---|---|---|---|
| **Cam disc** | 228 mm | 123 mm | 1.27 kg | 80 N | one precise metal part |
| Two racks on short rails | 234 mm | 140 mm | 1.34 kg | 76 N | needs a special spring, overloaded |
| Screw | 232 mm | 139 mm | 1.29 kg | 86 N | softest, needs an extra angle sensor |
| Crank and rods | 219 mm | 140 mm | 1.21 kg | 56 N | weakest grip, rods stand out |

<!-- source: docs/studies/bodies.md, L1 to L4. Grip at 1.5 N m, weakest opening. "Overloaded" = Goodman 0.90, below 1 -->

**What won.** The cam disc. It has no teeth, no belt and no rail. We can shape the groove so that it fits the spring: the motor never has to fight a peak. It is also the narrowest. At the open end the groove runs round, so the hand can park open and the motor can rest. Whether it really stays there without power is on the test plan.

**What it costs.**

- The disc is a demanding part: 7075 aluminum, 89.4 mm across, hard anodized, grooves within 0.05 mm. We guess C$115 for one. It could be C$57 or C$287, we have no quote.
- The motor grips parts up to <!--=link.grip_wide_mm-->134<!--/--> mm. Wider than that, only the springs hold.
- The fingertip drops from <!--=link.tip_closed_mm-->230.8<!--/--> to <!--=link.tip_open_mm-->211.1<!--/--> mm above the robot while the hand opens. Your robot program must follow this.

<!-- source: bom/README.md CU04, US$80 (40 to 200) times usd_cad; mechanical/link/calc.py -->

**What would change our mind.** A quote at the top of that range, or a printed trial disc that does not run smoothly. Then the two racks are next.

### OLGA Iris: one gear and three arms

Three round fingers push a round part to the middle from every side. We compared three ways to move them with one motor:

| In the first comparison | Opening | What we saw |
|---|---|---|
| **One gear and three toothed sectors** | 4 to 150 mm | few parts, and the sectors can be printed |
| Cam disc with three grooves, as in OLGA Link | about 85 mm | it could park open, but for a wider opening the grooves get too steep |
| Spiral plate, like the chuck of a lathe | depends on the plate | the jaws slide under load, and friction takes a part of the grip |

**What won.** The gear, because of the wide opening. The gear on the motor is bought steel, the three sectors are printed. Each arm turns in two ball bearings.

Then we looked for better sizes: 16 planned variants, then 161 hands with other gears and arms. The best one that is not wider would hold 24.9 N per finger for hours at its weakest opening, ours holds 24.4 N, both before friction is taken off. So the sizes stayed. [All 16 variants](results/design_experiments.md).

**What it costs.**

- A finger that touches alone gets the force of all three. So the firmware gives only as much torque as one printed arm can take: <!--=iris.hours_low_N-->22<!--/--> to 50 N on each finger.
- The arms swing outside the body. Between standing tubes the fingers need <!--=tubes.iris_row_from_mm-->12<!--/--> to <!--=tubes.iris_square_to_mm-->24<!--/--> mm of room.
- It cannot park. Without power the springs close it, and they hold less than in the two other hands.
- A tube far off the middle can jam between two fingers, sooner on a rough surface: [the test with tubes](results/round_parts.md).

**What would change our mind.** A third finger that touches much later than the first. The tolerance calculation says 0.42 mm in a typical hand. The build guide checks it.

<!-- source: first comparison: our notes of 1 January 2027, geometry only. 24.9 and 24.4 N: docs/results/design_experiments.md, record iris_best. 0.42 mm: mechanical/tolerances/iris_drive.md, last finger at 80 mm -->

## 4. Everything in one body

**The question.** A motor and an electronics box behind the hand are easy to reach. Why squeeze them inside?

![Three views of the old idea: motor and electronics box stand out behind the hand](img/why_block_outside.jpg)

![OLGA Link and OLGA Rail with the front shell off: motor, drive, springs and board sit inside](img/why_inside.jpg)

The first picture is the idea we dropped. The second shows OLGA Rail on the left and OLGA Link on the right, without the front shell.

| | Block outside, study, Rail / Link | Final OLGA Rail | Final OLGA Link |
|---|---|---|---|
| Depth | about 103 mm / about 103 mm | <!--=rail.depth_mm-->72<!--/--> mm | <!--=link.depth_mm-->72<!--/--> mm |
| Width closed | not compared | <!--=rail.width_closed_mm-->160<!--/--> mm | <!--=link.width_closed_mm-->119<!--/--> mm |
| Robot to fingertip, closed | 158 mm / 214 mm | <!--=rail.tip_closed_mm-->168.5<!--/--> mm | <!--=link.tip_closed_mm-->230.8<!--/--> mm |
| Mass | 1.46 kg / 1.77 kg | <!--=rail.mass_kg-->1.40<!--/--> kg | <!--=link.mass_kg-->1.29<!--/--> kg |

<!-- source: the study with the block outside: planes -76.7 to 26.5, seat 96 and 152 plus the 62 mm finger. -->

**What won.** One body. In a bin, everything that stands out behind the hand hits the wall before the fingers reach the part. One closed shape also keeps chips and cables away from the drive.

**What it costs.** OLGA Link and OLGA Rail became 10 to 17 mm longer than the block layout. The motor heats the plastic around it, and we allow 60 °C there. That limit, not the motor, sets the grip you can hold all the time. And you take more apart to reach a part inside.

**What would change our mind.** A motor that measures much hotter than our simple heat model says.

## 5. Printed shells, metal where it counts

**The question.** Why not print it all? Or why not mill it all?

The shells are PET-CF, a stiff printing plastic with short carbon fibers. They are the frame, there is no metal skeleton inside. A print is weaker between its layers than along them, so we use two limits:

| Our limit for PET-CF | Along the layers | Across the layers |
|---|---|---|
| Short load | 16 MPa | 8 MPa |
| Held for a long time | 10 MPa | 5 MPa |

<!-- source: docs/studies/assumptions.md, section 7 -->

Where the calculation went over the limit, or where heat or wear is high, the part became metal:

| Metal part | Hand | Why not plastic |
|---|---|---|
| Robot Plate | all | flat seat, tight pin hole, carries every load into the robot |
| Motor Plate | all | the warmest place. Plastic under load slowly gives way there. It also spreads the heat |
| Foot Strips | all | the four side screws of the foot. On OLGA Rail the wall falls from about 40 to 5 MPa across the layers, at 100 N from the side on one fingertip |
| Jaw | Rail | a printed jaw reached 61 MPa in the study, at only 50 N |
| Hub | Rail, Iris | carries the gear on the motor |
| Deck | Rail | 1.5 mm thin, keeps chips off the gear |
| Cam Disc | Link | a small roller presses on a thin line |
| Lever Plates | Link | hold the roller pin and the arm pin, only 4 mm thick |

<!-- source: Foot Strips: mechanical/common/olga_shared.py STRIP and mechanical/rail/fem_local.py, 211 N on one screw = 100 N sideways at one fingertip of OLGA Rail. Jaw: docs/studies/bodies.md, R3 -->

The Foot Strips came last. They are small aluminum pieces, glued flush into the foot around the side screws. The calculation showed that a knock from the side overloads the foot first.

**What it costs.** The metal parts for one hand are about C$<!--=link.metal_cad-->266<!--/--> for OLGA Link, C$<!--=rail.metal_cad-->286<!--/--> for OLGA Rail and C$<!--=iris.metal_cad-->128<!--/--> for OLGA Iris. These prices are guesses. See [how to order the metal](../mechanical/ORDER_METAL.md).

**What would change our mind.** Printed bars that break earlier across the layers than we assume, or a shell that bends for good near the motor. Then more metal goes in.

## 6. Springs close the hand, a brake slows it

**The question.** What should the hand do when the power goes? This happens at every emergency stop on a robot that switches its tool supply off, for example a UR.

| Way to hold without power | Grip that stays | Why not |
|---|---|---|
| **Springs** | set by the spring | chosen |
| Power-off brake on the motor | exactly as before | 160 g and about C$53 more. A trapped hand stays trapped until 24 V are back |
| Constant-force springs | the same at every opening | rated for only 25,000 to 50,000 strokes |
| Gas spring | nearly the same | about 71,000 strokes, and too much friction |
| Self-locking screw | as before | slow, and the motor current says little about the grip |
| Motor wires shorted | none, the jaws creep | only good for slowing down |

<!-- source: docs/studies/hold.md -->

**What won.** Plain steel springs. They keep a grip without power, and they hide the play as well.

| Grip of the springs alone, per finger | Closed | Half open | Open |
|---|---|---|---|
| OLGA Link | <!--=link.springs_closed_N-->29<!--/--> N | <!--=link.springs_half_N-->38<!--/--> N | <!--=link.springs_open_N-->49<!--/--> N |
| OLGA Rail | <!--=rail.springs_closed_N-->22<!--/--> N | <!--=rail.springs_half_N-->38<!--/--> N | <!--=rail.springs_open_N-->55<!--/--> N |
| OLGA Iris | <!--=iris.springs_closed_N-->7<!--/--> N | <!--=iris.springs_half_N-->12<!--/--> N | <!--=iris.springs_open_N-->47<!--/--> N |

We wanted 25 N everywhere on OLGA Link and OLGA Rail. With dry pads and a reserve of two that holds a part of 1 kg. OLGA Rail is a little below it when nearly closed, and we accepted that. OLGA Iris is far below it: a stronger spring does not fit round its pivots and would also load the printed teeth all the time. It keeps light parts only.

**The price is that the hand is a trap.** Springs pull it shut at any time, so the board has a brake. A transistor sees that the robot's 24 V are gone and turns the motor into a brake. This needs no program. In a simulation with springs a little stronger than the final ones, from 70 mm open:

| 24 V switched off | Time to close | Highest speed of one finger |
|---|---|---|
| No brake | 0.13 s | 969 mm/s |
| Only a protection diode | 0.24 s | 307 mm/s |
| Relay and resistor | 1.4 s | 34 mm/s |
| **Transistor** | 1.0 to 1.6 s | 36 to 63 mm/s |

<!-- source: electrical/olga_board/README.md, table of the brake simulation -->

The transistor won over the relay because it has no moving contact and also helps in normal fast closes.

> **The brake does not help in every case.** If the 24 V stay on and the motor driver dies, an open hand snaps shut in about 0.2 s. Nothing stops that. Keep your hands away from an open powered hand. OLGA is not a safety device. Read [SAFETY.md](../SAFETY.md).

**What else it costs.**

- The motor works against the springs while the hand is open. So let OLGA Rail wait at <!--=rail.wait_opening_mm-->90<!--/--> mm or less, and OLGA Link at <!--=link.wait_opening_mm-->60<!--/--> mm or parked fully open.
- Very soft grips are hard. The smallest clean grip of OLGA Rail is about 11 N closed and 14 N open.
- The springs of OLGA Rail wear. Change them after 400,000 full strokes.

<!-- source: mechanical/rail/calc.py "smallest clean" and spring life -->

**What would change our mind.** A dead motor that does not feed its own plug. Then the brake has nothing to work with. Test this on the bench before anything else. If you must keep a light grip exactly as it was, take the power-off brake.

## 7. One board for all hands

**The question.** Why through-hole parts on one copper layer, when small surface parts and two layers are normal?

| | Ordered board (PCB) | Perfboard, a board full of holes |
|---|---|---|
| Layout | the same, every part in the same hole | the same |
| Bare board | about C$5 for five | about C$4 for three |
| You need | an order and some waiting time | thin wire and patience |
| Parts and solder joints | 31 parts, 114 joints | the same, plus the wires that replace the copper |

<!-- source: electrical/olga_board/README.md, US$3.50 for 5 at JLCPCB with the cheapest shipping, US$2.95 for 3 Adafruit 4786, times usd_cad -->

**What won.** One layout, 70 x 50 mm and at most 12 mm high, that fits all three hands and both ways to build it. You can repair it with a normal soldering iron. The hands also share one firmware and one set of spare parts.

**What it costs.** Eight wires on top, because one layer cannot cross itself. The parts are larger than they need to be. There is no place for a stepper driver. The parts for one board cost about C$62.

<!-- source: electrical/olga_board/README.md, about US$43 -->

**What would change our mind.** A shop that places all parts for you at the same price. Then a smaller two-layer board makes sense. Build guides: [PCB](../electrical/olga_board/BUILD_PCB.md), [perfboard](../electrical/olga_board/BUILD_PERFBOARD.md).

## 8. No finger that wraps around the part

**The question.** Some grippers have fingers that fold around a part. Why does OLGA only pinch?

Adding a spring to our arms does not do it. The finger needs one more joint, a knee, with a stop and a spring:

| In the study | Plain arms, as in OLGA Link | With a knee |
|---|---|---|
| Part of the pad that pinches in parallel, half open | whole pad, 62 mm | only the top 18 mm |
| Width closed | 151 mm | 209 mm |
| Extra price | none | C$115 to C$170 |

<!-- source: docs/studies/scripts/adaptive_calc.py, arms of the study, US$80 to 120 times usd_cad -->

There are also patents on such fingers, some of them listed until November 2032. In our reading they cover the useful forms. This is an engineer's reading, not legal advice, and we did not search design patents or patents in Asia. Look into it yourself before you build a finger with a knee.

**What won.** Plain arms and a flat pinch. Friction does the work. For round parts there is a soft finger with ribs that bends around a bar, see [fingers](how_it_works/fingers.md).

**What it costs.** Large, smooth or oily parts are hard to hold. In the study, 100 N per finger held about 2.7 kg dry, but only 1.4 kg oily.

<!-- source: docs/studies/scripts/adaptive_calc.py, friction 0.4 and 0.2, robot at 5 m/s2, factor 2 -->

**What would change our mind.** Many smooth parts wider than about 90 mm, and patents that have ended.

## 9. Steel rails, not rods

**The question.** Round rods with ball bushings are cheap and forgiving. Why rails for OLGA Rail? MGN9 is a common small rail, 9 mm wide, with a ball bearing block that slides on it.

| In the study, for both jaws | Margin against denting the balls | Fingertip moves at 50 N, guide only | Mass | Body |
|---|---|---|---|---|
| **Two MGN9C blocks per jaw** | 12 | 0.01 mm | 194 g | rail 150 mm long |
| One MGN12H block per jaw | 4.3 | 0.07 mm | 269 g | 14 mm deeper |
| Two MGN7C blocks per jaw | 3.7, but only 1.1 from the side | 0.04 mm | 97 g | rail 130 mm long |
| Two shared 10 mm rods | 4.5 | 0.19 mm | 591 g | about 290 mm wide |

<!-- source: docs/studies/guides.md, grip 100 N, blocks 40 mm apart -->

**What won.** Two small blocks, 40 mm apart, on one rail per jaw. The distance between the blocks matters more than their size. The rails are screwed straight into the printed shells.

**What it costs.** Rails collect chips, and small ones have seals only at the ends. The printed seat must be flat. Aim for 0.03 mm. You check it with a ruler and a strip of paper.

**What would change our mind.** Printed seats that you cannot get flat enough. Then a metal bar behind each rail is the next step.

## 10. The camera is an add-on

**The question.** A robot that picks from a bin needs to see. Why is the camera not inside?

**What won.** A printed bracket outside, held by the same four side screws as the hand. It fits OLGA Link, OLGA Rail and several cameras. It does not fit OLGA Iris, because that body gets wider right above the foot, where the bracket stands. It is meant to break before the robot or the hand does. With the USB camera it adds about 87 g.

**What decided.** The distance. The lens sits only about 120 mm from the fingertips on OLGA Rail and 160 to 180 mm on OLGA Link:

| Camera | Shortest distance for depth | Fits |
|---|---|---|
| Simple USB camera | no depth | yes, focus not known yet |
| RealSense D405 | from 70 mm | yes |
| OAK-D | about 200 mm | too close |
| RealSense D435 | 195 to 280 mm | too close |

<!-- source: mechanical/common/OLGA_SHARED.md, mechanical/common/CAMERA.md; distance to the fingertips worked out from the lens 63 mm above the flange -->

**What it costs.** The bracket makes the hand wider, so it can touch the wall of a deep, narrow bin.

**What would change our mind.** A small depth camera that sees at 100 mm and fits behind the front shell. More: [camera](how_it_works/camera.md).

## 11. A plate stays on the robot

**The question.** Why is there a separate Robot Plate, when the hand could bolt straight to the robot?

**What decided.** In a slim body the motor or the board sits right above the four robot bolts. No tool gets there.

**What won.** An 8 mm aluminum plate that stays on the robot. The hand goes over it like a cap, and four M4 screws hold it from the two narrow sides. To change from OLGA Link to OLGA Rail you undo four screws and one plug.

**What it costs.**

- 57 g and one more metal part.
- Four screws in printed walls. They were the weakest place of the hand, so the [Foot Strips](#5-printed-shells-metal-where-it-counts) went in there.
- The hand also fits turned by half a turn. Always point the cable to the robot's plug.
- The bolts in the robot must be M6 x 10. A 12 mm bolt goes 8.3 mm into the robot, and Universal Robots allows 8.

<!-- source: mechanical/common/OLGA_SHARED.md; mechanical/common/olga_shared.py -->

**What would change our mind.** Side screws that come loose or crack the foot in a test.

## 12. Made to be built by somebody else

**The question.** Many home-made grippers work once, for the person who drew them. What must a design do so that you can build it too?

We used two rules from industry. Design for manufacturing (DFM): every single part is easy to make. Design for assembly (DFA): few different parts, and each one goes in easily and the right way round.

| Rule | What it means here |
|---|---|
| Few metal parts made to order | <!--=link.metal_kinds-->6<!--/--> drawings for OLGA Link, <!--=rail.metal_kinds-->6<!--/--> for OLGA Rail, <!--=iris.metal_kinds-->4<!--/--> for OLGA Iris. Most are flat plates. Only the cam disc, the hub and the jaws are real milling or turning work |
| Prints without cleaning up | Only the two lever covers of OLGA Link need supports. One nozzle, 0.4 mm. Each part lies so that the layers run along the force |
| One part does several jobs | The shells are frame, cover and cooling at the same time. Pads, USB flap and cable grommet just push in, without screws or glue |
| Use the same part twice | <!--=all.same_kinds-->14<!--/--> kinds of parts are the same in all three hands: motor, board, cable, foot, plate. OLGA Link and OLGA Rail share <!--=both.same_kinds-->21<!--/-->, with the fingers. Both jaws are one drawing. The two lever plates have the same outline and are a mirror pair |
| Few tools | Four hex keys for the whole hand: 1.5, 2, 2.5 and 4 mm |
| It fits, or you know it early | Small [test prints](../mechanical/print_coupon/README.md) show if the holes come out right on your printer, before you print a shell for hours. Printed jigs hold the parts where a ruler is not enough |
| It cannot go in wrong | The two plugs of the board have 4 and 6 pins. A cross key sets every finger. Where a part does fit two ways, the step says so |
| Test before it is closed | All hands move the first time without springs, before the body is screwed together for good. A mistake then costs minutes and not an evening |

**What it costs.** The hands still have many small parts:

| | OLGA Link | OLGA Rail | OLGA Iris |
|---|---|---|---|
| All pieces | <!--=link.all_pieces-->138<!--/--> | <!--=rail.all_pieces-->181<!--/--> | <!--=iris.all_pieces-->94<!--/--> |
| Different parts | <!--=link.all_kinds-->52<!--/--> | <!--=rail.all_kinds-->47<!--/--> | <!--=iris.all_kinds-->35<!--/--> |
| Screws, and sizes of screws | <!--=link.screws-->31<!--/-->, <!--=link.screw_kinds-->7<!--/--> sizes | <!--=rail.screws-->74<!--/-->, <!--=rail.screw_kinds-->11<!--/--> sizes | <!--=iris.screws-->34<!--/-->, <!--=iris.screw_kinds-->7<!--/--> sizes |
| Steps in the build guide | <!--=link.steps-->15<!--/--> | <!--=rail.steps-->15<!--/--> | <!--=iris.steps-->13<!--/--> |

- **OLGA Rail** has more screws, because every rail and every block is screwed down.
- **OLGA Link** has fewer screws, but more glue. The bearings are glued into the arms, and that needs a night to get hard. You cannot take them out again.
- **OLGA Iris** has the fewest parts. In return its teeth and bearing seats come straight out of the printer, so print the test coupon first.
- **Heat-set inserts** need a soldering iron and a steady hand. Try it on a test print first.
- **Springs under load** are the one step that can hurt you. OLGA Link and OLGA Rail have a printed tool for it, on OLGA Iris three drill bits hold the springs.

**What would change our mind.** A first builder who gets stuck. If that is you, please open an issue and say at which step.

<!-- source: mechanical/link/table.py, mechanical/rail/table.py, mechanical/iris/table.py, steps.json and print/parts.csv of all hands -->

## 13. The last changes before the first hand

**Stronger arms and shells on OLGA Link.** The last strength run of the whole hand showed the inner arms over our limit in a grip of 70 N that lasts for hours: 14.9 MPa along the layers, 10 allowed. The arms and both shells got more material, and the same place now sees 9.2 MPa. One place stayed over the limit, the plastic round the glued pins of the outer arms. There is no room for thicker pins. So for many hours we say 45 N or less, and 35 N or less on parts wider than 100 mm. The tables before and after: [strength of OLGA Link](../dev/simulation/fea/olga/results/link.md#before-and-after-the-last-change-of-the-cad).

**OLGA Iris after its first strength run.** The screw that holds each steel finger core bent the printed arm when it was tightened with 1.0 N m. It now gets 0.5 N m, and epoxy holds the core. The root of the crown beside the stops is 4.5 mm thick, it was 2. And the hexagon of the finger core is turned by 30 degrees: before, one of its corners pushed on the printed arm when the hand was wide open, now a flat side does. At the widest opening the hand holds 46 N for hours and 50 N for a short time. One finger alone against a fixed part is still too much. Even with the low torque limit that the firmware keeps, the arm sees 1.1 to 2.4 times our limit for short loads. Wide open that is 39 MPa, and at about 40 the plastic bends for good. So never close the hand on a fixed part that only one finger can reach. The numbers: [strength of OLGA Iris](../dev/simulation/fea/olga/results/iris.md).

**A steel nut for each finger.** On OLGA Link the finger screw first went into a brass insert, melted into the printed knuckle. A whole finger then hangs on one brass thread in warm plastic, and an insert that turns ruins the knuckle. Now the M5 screw goes into a steel nut, pressed into a pocket of the knuckle from the front. The screw pulls the nut against the plastic, and you can replace it. OLGA Rail needs no nut: its screw goes into a thread in the aluminum jaw.

**A second round of picking runs.** The first picking runs, 40 per bin, were from before these changes. On 2 January 2027 we ran them again with the parts of that day, with other piles, and with OLGA Iris. OLGA Link and OLGA Rail came out nearly the same as before. A better picking program that lets the hand lean away from the wall exists, but it was only tried in short runs. It is in the repository as a [patch](../dev/simulation/mujoco/improved/README.md), and its numbers do not count as results.

**One address.** The website is [olga.hronk.ca](https://olga.hronk.ca). The files, and the place for questions, are the repository on GitHub.

**What would change our mind.** The first real hand. From here on a measurement is worth more than one more calculation.

<!-- source: dev/simulation/fea/olga/results/link.md, table before and after, grip_70N_held, Inner Arm along the layers. OLGA Iris: dev/simulation/fea/olga/results/iris.md, mechanical/iris/params.py CORE_TURN. Picking: dev/simulation/mujoco/README.md -->

## What is still a guess

| Guess | How to find out |
|---|---|
| Prices of the metal parts. No shop has given a quote | ask for one with the drawings |
| The brake works when the motor driver is dead | bench test, before your hands come near |
| Strength of PET-CF across the layers | print and break your own bars |
| Heat. Our models of the same motor do not agree: <!--=link.torque_always_Nm-->1.25<!--/-->, <!--=rail.torque_always_Nm-->1.05<!--/--> and <!--=iris.torque_always_Nm-->1.10<!--/--> N m | watch the temperature the motor reports |
| Real play and friction | measure it with a dial gauge |
| How well the three fingers of OLGA Iris meet, and when a tube jams | put a round block between them, see the test plan |
| OLGA Link stays parked without power, also after a bump | bench test with a block between the fingers |
| Thread depth in the motor ring. The maker gives none | measure before you order the motor plate |
| Side load the motor shaft may take | ask the maker |
| Current the tool plug of the CR3 can give | ask the maker, start with a low limit |
| Focus of the USB camera so close | try it |

The [test plan](../dev/tests/README.md) has a line for most of these. If you build a hand and find a number that is wrong, please open an issue.
