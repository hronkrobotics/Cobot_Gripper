# Motor control for all three hands

One controller runs OLGA Rail, OLGA Link and OLGA Iris, with the same motor, board and firmware. Every result below comes from a simulation on a PC. No motor has run this code yet.

How to flash and use it: [README.md](README.md).

| Folder | What it does |
|---|---|
| `lib/ak45_can` | builds and reads the CAN frames of the AK45-10 (V3 driver) |
| `lib/grip_control` | moves, finds the part, holds the force, handles heat and faults |

Neither knows anything about the ESP32, so both can be tested on a PC:

```
python tools/run_tests.py        # all tests of the firmware
python study/study.py            # the simulation behind the tables and the picture below, some minutes
python study/study.py peak       # only one table: peak, peakPerSpeed, stroke, hours, gains or robust
```

## The three drives

OLGA Rail: a 24 tooth pinion on the motor moves two racks with the jaws. OLGA Link: a cam disc on the motor moves two arms for each finger. OLGA Iris: a gear with 18 teeth on the motor turns three toothed sectors, and each sector carries one arm with its finger. `tools/make_grippers.py` reads the motion files of the CAD, `motion.json` in `mechanical/rail`, `mechanical/link` and `mechanical/iris`, and writes the tables of the firmware, of the simulated gripper, and this one:

<!-- drives -->
| | OLGA Rail | OLGA Link | OLGA Iris |
|---|---|---|---|
| Motor turn from closed to fully open | 334 deg | 262 deg | 289 deg |
| From stop to stop | 339 deg | 273 deg | 298 deg |
| Rows in the firmware, largest error | 2, 0.001 mm | 10, 0.009 mm | 15, 0.001 mm |
| Opening for one rad of the motor | 24 mm | 29 to 37 mm, 0 at the end | 14 to 38 mm |
| Springs closed, at 70, 130 mm and fully open, each finger | 22, 39, 53, 55 N | 29, 38, 48, 49 N | 7, 12, 26, 47 N |
| Motor may close with, closed, at 70, 130 mm and fully open | 2.07, 1.65, 1.29, 1.23 N m | 1.90, 2.42, 1.52, 0.30 N m | 1.05, 0.88, 0.55, 0.30 N m |
| Slowly near the stops | closed: the last 5 mm, open: the last 5 mm. At most 30 rpm, homing 10 rpm | closed: the last 5 mm, open: the last 5 deg. At most 30 rpm, homing 10 rpm | closed: the last 6 mm, open: the last 6 mm. At most 30 rpm, homing 10 rpm |
| Motor may stand for ever | 1.05 N m. From warm 2.07 N m for 67 s. Time constant 9 min | 1.25 N m. From warm 2.43 N m for 275 s. Time constant 38 min | 1.1 N m, more than it may close with |
| Grip for hours, each finger, parts of 10, 40, 80, 120 mm and the widest | 64, 71, 80, 80, 80 N | 59, 54, 48, 39, 35 N | 22, 23, 27, 37, 46 N |
| Holding it fully open takes | 1.33 N m without friction | nothing, it parks | 1.02 N m without friction |
| The motor stays cool while it waits | up to about 92 mm | up to about 58 mm, or parked at 140 mm | up to about 150 mm |
| After homing it stands at | about 92 mm | 140 mm, parked | about 12 mm |
<!-- /drives -->

A table row of the firmware holds motor angle, opening, slope (mm of opening for one rad) and spring force. The rows sit close together where the cam gets flat. Pad force of the motor on each finger = `1000 x torque x efficiency / slope / (fingers / 2)`. Every finger moves half of the opening, so three fingers need 1.5 times the torque of two for the same force on each. The opening of OLGA Iris is the diameter of a round part between its three fingers.

**The whole way from stop to stop must fit in 345 deg of motor turn.** The motor knows its angle only within one turn after power on. A longer table is refused, because the angle could be a whole turn wrong.

## How it works

**The motor closes the fast loop.** The board sends one MIT frame every 2 ms. The motor then makes
`torque = kp (position - actual) + kd (speed - actual) + torque`.

- **Moving:** kp and kd follow a planned move. The torque field carries springs, friction and acceleration.
- **Gripping:** kp is 0. The torque field makes the pad force and kd only damps.
- **Resting:** no torque at all. Closed on nothing the springs hold the pads together, and OLGA Link parks when it is fully open.
- **Off or in a fault:** only kd, no push. It is a brake for the springs.

Moves are planned in motor angle, not in mm. At the end of the cam the motor turns and the fingers stand still, there mm say nothing.

**Contact.** There is no force sensor. The controller compares the measured motor current with what the move should need. More than 4 N extra per finger, on top of a friction margin, for 2 ms counts as contact. A noisy motor signal can look like a contact, see the simulation.

**Fast, then slow.** The force of the first hit depends on speed. If nobody knows the part width, the fingers close at a speed that is gentle enough for the asked force (10 N: 33 mm/s, 38 N or more: 125 mm/s). OLGA Iris has stiffer fingers: 10 N: 25 mm/s, 20 N: 50 mm/s, and its motor allows no finger more than about 99 mm/s. If the width is sent along, they go fast and slow down 6 mm before it.

**Force.** After contact the torque ramps to the goal at 400 N/s. If the hit was too hard, the controller lets friction work the other way until the force has come down. Then it takes the friction part out of the torque, which saves current. Asked for 100 N, OLGA Rail gives a little less: the torque limit for one printed finger allows 2.07 N m when closed, and 100 N need 2.14 with the drag of the motor (0.14 N m) counted. That leaves 96 to 97 N, calculated, and 97 to 98 N in the simulation. OLGA Link gives 83 to 99 N, calculated, for parts up to 134 mm. OLGA Iris gives 24 N on a thin part and 50 N on the widest (simulated), because one of its fingers alone must not get more. If the fingers close 1.5 mm further, the part is lost: they close again gently, or stop, as asked.

**There is no grip from inside.** An opening move that meets something stops as blocked. Nobody can set a force for it.

```mermaid
stateDiagram-v2
    [*] --> Off
    Off --> Homing: home rail, link or iris
    Off --> Ready: activate
    Homing --> Ready: done
    state Ready {
        Standing --> Moving: go to
        Moving --> Standing: arrived
        Moving --> Gripping: contact
        Gripping --> Moving: open, or part lost
        Moving --> Resting: parked, or closed on nothing
        Resting --> Moving: go to
    }
    Ready --> Fault
    Homing --> Fault
    Fault --> Off: reset
```

## Parking (OLGA Link)

A command to open fully ends on the parking place, a few degrees past the point where the hand is fully open. Then the motor lets go within 0.2 s, and the controller looks if the fingers stay. If they slide off, it tries three more times and then holds them with the motor, as OLGA Rail does.

- After power on a parked hand is recognized by its angle. Activating moves nothing, and the motor stays without torque.
- A parked hand stays open without power. **An open hand that is not parked closes.** The last 0.5 mm make the difference: `PARKED` in the registers says it.
- Leaving the parking place needs little torque. It stays inside the torque limit, which is only 0.3 N m there.
- **A part of 134 to 140 mm** is held by the springs almost alone. The controller still adds what the limits allow. The shown force is less exact there: up to 8 % too high in the simulation.

## Rules it keeps

- **Nothing moves at power on.** The board does not send a single command until somebody activates. Activating does not move the fingers, needs a stored homing, and waits until the fingers have stood still for 0.1 s. Right after power on it also waits up to 3 s for the first message of the motor, because nobody has measured yet how long that one takes to start. The torque limit then rises over 0.3 s, and a move waits for that.
- **Never more torque than the drawing allows at this opening**, closing and opening, in every state. If one finger alone meets something, it carries the whole motor, and the limits count for that case. The commands are built so that also a finger that is stopped dead stays inside. Grip with more than possible: it grips with what is allowed and says `limited`.
- **Slowly to the stops.** The last bit before both ends goes at 30 rpm of the motor at most, see the table above. At full speed a jaw would hit its stop with about 680 N, and the plastic behind it could break. A zero that is lost without a new homing takes this protection away: then the limits lie in the wrong place.
- **Homing only on command**, never by itself, 13 to 20 s:
  1. Close gently. Nobody knows yet where the fingers are, a parked hand included.
  2. Open slowly to the stop, with only as much torque as the springs take and at most 0.3 N m more. This gives the zero, and shows if the type is right.
  3. Close until the pads meet. Friction and springs are measured on the way.
  4. Open again, which gives the other half of friction and springs: OLGA Link to its parking place, OLGA Rail to where the motor may hold for ever, OLGA Iris to 100 mm.
  5. Only OLGA Iris: close to 12 mm and wait there. If the motor let go of a wide open hand, the springs would shut it so fast that the blow comes close to what the printed arms can take.

  The first two steps go at 10 rpm of the motor, because the place of the stops is not known yet.

  Do it once after assembly and after every change of motor, fingers or pads, with nothing between the fingers.
- **The board must know which way the motor turns,** else it starts no homing and no trial. The CAD says which way a hand turns its motor when it opens, as you look at the turning face of the motor: clockwise on OLGA Rail and OLGA Iris, counterclockwise on OLGA Link (`opens_clockwise` in the motion files). Nobody knows yet if the angle of a real motor grows or falls when its face turns clockwise. So somebody turns it once by hand and the board stores the answer, with the command `direction`. Another answer than before erases the homing.
- **A wrong direction is found by the homing.** It then closes where it wants to open. If the closed hand does not open although the motor pushes more than the springs can take, or if the fingers move the wrong way, it stops with detail 17 and only brakes. Simulated from every opening, with springs of 0.8 to 1.2 x the drawing and up to 1.5 times the friction: it is found after at most 2.5 s, the motor presses the closed fingers with at most 1.0 N m (Rail), 1.4 N m (Link) or 0.8 N m (Iris), and a finger moves with at most 126, 208 or 66 mm/s.
- **Homing needs the type.** All hands have the same motor, so the board cannot see which one it is in. Homing compares the measured way from stop to stop, and looks if the springs still pull at the open stop: on OLGA Link they do not. If it does not fit, it refuses: detail 14, or detail 7 if the way is too short, for example with a part between the fingers. On OLGA Iris it also refuses springs that are more than 20 % weaker or stronger than drawn, because then one of the three is missing.
- **Closed on nothing** the motor lets go. The springs press the pads together. Soft pads give way by 2 to 3 mm, so the opening may be below 0.
- **Fingers that somebody pushes away stay there**, they do not jump back when he lets go.
- **Supply:** at most 1 A, and 0.6 A on average, both calculated. The motor does not report its supply current over CAN. 1 A suits the CR3, whose limit is not published. A UR3e and all CB3 arms give 0.6 A: type `set current 6`. Stay at 1 A with the other UR arms.

## Heat

The motor sits in a closed plastic body. The motion files say which torque may stay for ever and how long more is allowed. The controller adds up torque x torque, with one time constant, see the table above. The driver temperature that the motor reports counts too, whichever is worse. The winding temperature is not on CAN.

| Heat used | What happens |
|---|---|
| after power on | it assumes 64 %: a motor that has worked for hours. **A motor that is hotter than that is only noticed by its driver temperature** |
| 85 % | warning bit |
| 90 to 100 % | a grip may use less and less torque, down to what may stay for ever. By at most 0.2 N m in a second, that is about 1 N in 0.1 s |
| 100 %, and driver above 65 °C | down to 70 % of that at 80 °C |
| driver at 85 °C | no new closing until it is below 65 °C. Opening always works, a grip stays |

100 N on a 60 mm part bring the warning after 1.3 minutes on OLGA Rail and 3.3 minutes on OLGA Link, and end at 88 and 82 N (simulated). OLGA Iris gives its strongest grip on a 5 mm part for hours. There the warning comes after 26 minutes, and the force stays. A gentle grip on a wide part warms the motor too, because it holds the springs back: 5 N on a part of 130 mm use 99 % of the heat on OLGA Rail after 10 minutes, 15 N stay at 72 % (simulated).

For hours ask OLGA Rail for 60 N or less on every part, OLGA Link for 45 N or less on parts up to 100 mm and 35 N or less on wider parts, and OLGA Iris for 20 N or less on every part. What each hand may hold for hours by the width of the part stands in the table of [the three drives](#the-three-drives). The limit is the heat of the motor or the plastic, which slowly gives way under a long load. The motion files say which force one finger may hold for hours (`grip.long_N`). After 30 minutes above it the firmware sets a warning, bit 7 of register 2007. It never lets go because of that. The 30 minutes are chosen, not measured. Without power the springs of OLGA Link press a part wider than 100 mm with 43 to 49 N, a little more than our limit for the plastic for hours. So do not leave a wide part in the hand for many hours with the power off.

**Standing open is never given up because of heat.** The fingers would close although nobody asked for it. OLGA Rail needs about 1.27 N m to stay fully open, and only 1.05 N m may stay for ever. So after hours at 140 mm the plastic at the motor would be about 75 °C warm instead of 60 (calculated, 25 °C in the room). The simple rule for users: **wait at 90 mm or less with OLGA Rail, and fully open (parked) with OLGA Link.** OLGA Rail that waits at 90 mm gets the warning after about 17 minutes, because it uses 89 % of the heat in the end. It may wait there all day: the plastic at the motor gets 56 °C warm (calculated, 25 °C in the room). The motor of OLGA Iris never gets too warm from waiting. But if the motor driver stops, its springs shut the hand at once, and after a long way the printed teeth can break. So an empty OLGA Iris waits at 12 mm or less, or about 10 mm wider than the next part. Register 2101 says up to where the motor stays cool, which is the whole way on OLGA Iris. The heat account counts the waiting, so the next strong grip can be weaker.

## Faults

| What happens | What the gripper does | gFLT |
|---|---|---|
| CAN silent for more than 0.2 s, while moving | asks for damping only, stops, stays in fault | 12 |
| the same, while gripping | keeps asking for the same torque, so a returning motor holds on. If the part is gone by then, it lets go after 1.5 mm | 12 |
| Motor says it started again | asks it to brake for 0.1 s, then sends nothing until somebody activates. It may already have heard one last command, and it reads the angle in it a turn wrong. Silence alone would let it run into a stop at full speed | 12 |
| Angle of the motor jumps, or lies further out than a MIT frame can say (12.3 rad) | brakes at once, no push, stays in fault. Without this the motor would run after a wrong angle with its full force | 12 |
| **Current through the brake of the board while the 24 V are there** | fault within 5 to 100 ms, no more moves, a grip stays. Asks to switch the 24 V off, because a resistor on the board gets very hot. Short pulses while the motor slows something down are normal | 12, detail 15 |
| 24 V below 18 V for 5 ms, or at once if the brake works | no push. Springs hold what they can | 10 |
| Power back | nothing moves. Activating takes over a part that the springs still hold | |
| Robot silent for 1.25 s, no command and no reading | stops. A grip stays a grip. The next command goes on | 9 |
| Motor reports a fault | no push, stays in fault | 8, 10, 12, 14 |

**Power cut.** The brake on the board works without software. The board sees the voltage of the robot drop at once, and the current through the brake 2 ms later. In the ms that are left it stops pushing and does not begin to write to its flash. A homing that is not stored then is simply gone.

With a broken CAN cable the motor cannot hear the board. What it then does is its own decision, see the last section.

## Simulation

The simulation contains the rotor, gearbox friction (0.1 N m) and play, finger mass, the stiffness of each finger, springs, 500 Hz messages with rounding, delays, the brake of the board, and the real curve of each hand with every row of the motion file. A finger of OLGA Rail or OLGA Link bends 1 mm for 20 N (assumed), one of OLGA Iris 1 mm for 50 N (calculated). The part is hard. The gentle-speed rule is switched off here to show the bare peak. The picture shows one touch moment on OLGA Rail, the table below the worst of twelve.

![Contact force over time](study/contact.png)

Worst peak on each finger in N, and the force it settles at. The peak is not short: it stays for about a quarter of a second, until the controller lets it down.

| Asked | Speed of one finger | OLGA Rail | OLGA Link | OLGA Iris |
|---|---|---|---|---|
| 10 N | 25 mm/s | 10.5, then 10.4 | 10.1, then 10.1 | 10.2, then 10.2 |
| 10 N | 50 mm/s | 14.6, then 10.3 | 12.4, then 10.0 | 14.3, then 10.2 |
| 10 N | 100 mm/s, OLGA Iris 88 mm/s | 25.6, then 10.3 | 21.2, then 10.0 | 25.3, then 10.2 |
| 30 N | the three speeds | 30.5 | 30.2 | 26 to 27, more is not allowed on this part |
| 70 N | the three speeds | 70.6 | 70.4 | 27, the same |

Contact is seen after about 18, 13 and 10 ms on OLGA Rail, 19, 12 and 9 ms on OLGA Link, and 12, 9 and 8 ms on OLGA Iris. Without any reaction 100 mm/s would give about 34 N (Rail), 24 N (Link) and 30 N (Iris): the moving rotor makes the peak. Fingers five times stiffer give 37, 28 and 24 N at 50 mm/s for a 20 N goal, so **soft pads help more than tuning**.

| Chosen | Value | Why |
|---|---|---|
| Position loop | 100 rad/s | 60 to 150 work with all three hands. 200 stops falsely on OLGA Rail and OLGA Iris |
| kp, kd moving | about 16 and 0.33 | from inertia and the line above. The rotor is most of it |
| Damping when pressing | 1.3 x critical | 0.7 to 2 make little difference here |
| Contact estimate | 250 rad/s | 400 gives up to 3 N less peak here, but real noise is unknown |

It still worked with half and 1.5 times the friction, no play and double play, 2 ms more delay, soft teeth, 20 % stronger springs and either position range of the manual. With double friction OLGA Rail and OLGA Iris work and OLGA Link refuses to home.

**Noise is the open question.** Everything above is without noise. With 0.05 A of current noise and 0.02 rad/s of speed noise (sizes assumed) none of 96 moves of each hand stopped falsely. With twice that, 70 of 96 did on OLGA Rail, 50 on OLGA Link and none on OLGA Iris, and `contactForce` = 8 N cured it. Homing with twice the noise refused none of 432 times, and the opening was wrong by 0.6 mm at most. With three times that no hand homes any more: it refuses with detail 14, OLGA Link also with 7, and the text about the type is then misleading. Measure the noise first.

**A torque constant that is 11 % off makes the force 9 to 13 % off.** Only a measurement can fix that: `set scale` corrects it. That counts for a motor whose reported current fits its command. Nobody knows yet if it does. All three hands home with 0.95 to 1.04 x the expected current and refuse at 0.92 x and below. Above that range OLGA Rail and OLGA Iris refuse at some motor angles, and OLGA Link at none. A motor that reads the torque field as ampere gives 1.13 x, one that counts with the 1.27 N m/A of the product page 0.89 x. So do test T04 before the first homing. `fieldPerNm` in `ak45_can.h` corrects it. Feedback every 10 ms, as in the maker's screenshot, is too slow: the controller refuses to start.

| Other results | OLGA Rail | OLGA Link | OLGA Iris |
|---|---|---|---|
| Homing, at most | 18.8 s | 18.3 s | 19.5 s |
| Full stroke, open / close, 1 A limit | 0.70 / 1.38 s | 0.72 / 1.09 s | 1.11 / 1.15 s |
| the same close with `BRAKE_WATTS` = 1 | 1.08 s | 0.92 s | 1.05 s |
| Most current from the 24 V on that way | 0.88 A | 0.94 A | 0.45 A |
| Holding a 60 mm part, 24 V side (3 W for electronics assumed) | 25, 50, 100 N: 0.13, 0.14, 0.36 A | 25, 50, 100 N: 0.14, 0.15, 0.57 A | 20, 25, 27 N: 0.14, 0.17, 0.20 A |
| 30 picks a minute, 100 N asked, average and peak | 0.25, 0.88 A | 0.29, 0.94 A | 0.20, 0.44 A |
| One finger alone hits something hard at full speed, 100 N asked | 196 N on it | 195 N on it | 126 N on it at 140 mm, 76 N at 5 mm |
| the same: torque compared with the limit of the parts | at most 0.01 N m above | at most 0.01 N m above | at most 0.01 N m above |
| Asked 100 N, parts of 120 to 140 mm | 98 to 97 N, shown 101 | 97 to 89 N, shown 100 to 94 | 40 to 45 N, shown 41 to 46 |
| Left after a power cut at 30 N, parts of 5, 60, 130 mm | 28, 30, 54 N | 30, 30, 47 N | 8, 12, 30 N |
| Way after the CAN cable breaks at 50 mm/s | 2.1 mm | 2.0 mm | 2.0 mm |
| Power cut with open fingers, cable pulled, brake works: speed of a finger at the end (calculated for test T06) | <!--=rail.shut_speed_low_mm_s-->41<!--/--> to <!--=rail.shut_speed_high_mm_s-->60<!--/--> mm/s | <!--=link.shut_speed_low_mm_s-->58<!--/--> to <!--=link.shut_speed_high_mm_s-->81<!--/--> mm/s | <!--=iris.shut_speed_low_mm_s-->62<!--/--> to <!--=iris.shut_speed_high_mm_s-->92<!--/--> mm/s |
| Current through a good brake in normal use | up to 0.22 A | up to 0.13 A | none |

**The torque limit in numbers.** All from the simulation, "over" means more than the drawing allows at this opening.

| What was tried | OLGA Rail | OLGA Link | OLGA Iris |
|---|---|---|---|
| One finger blocked at every opening, full force asked, closing | 0.01 N m over | 0.06 N m over | 0.07 N m over |
| the same, opening | 0.27 N m below | 0.04 N m over | not over |
| Parked and left 1000 times, dry to greased | does not park | at most 0.25 N m over, some ms | does not park |
| A million random commands with faults, cable breaks and power cuts, the three hands in turn | at most 0.9 N m over, more than 0.15 in 1.0 s of 29600 s | the same test | the same test |

The peaks come when commands turn round within ms, when fingers bounce, and after a CAN gap, because the first new command is a few ms old. The highest ones only brake fingers that were just knocked, for 1 to 3 ms. They are so short that they hardly turn the rotor: 0.003 N m s, and one normal fast move has 0.02 in its rotor. So the parts do not feel them.

**One case is longer, and the firmware cannot help it:** while the data wires are cut, the motor goes on with its last command until its own timeout. If the fingers are pushed in that time, it can pull with all that its phase current limit allows, 2.6 N m, and 1.6 N m on OLGA Iris. That is up to 0.17 N m over the limit of the cam of OLGA Link. Wide open it is up to 1.4 N m (Rail) or 1.3 N m (Iris) over what one printed finger alone should get. The timeout is set in the PC tool of the motor, and so is the current limit, see [motor settings](README.md#a-motor-settings).

**After homing the friction may change**, by new grease, wear or cold. Up to 1.4 x and springs up to 5 % stronger or weaker OLGA Link parked every time (simulated). With 1.8 x and 10 % stronger springs it stopped on the way with "blocked". So home again after new grease, springs or fingers.

**The force of OLGA Iris depends on the width of the part.** A finger that is blocked alone has to take the whole motor and all three springs, and its arm must not bend for good. The springs press harder the wider the hand is open. So the motor may add less there, and the grip gets stronger all the same. Simulated, force on each finger:

| Part | 5 mm | 40 mm | 80 mm | 120 mm | 148 mm |
|---|---|---|---|---|---|
| 20 N asked | 20.1 N | 20.2 N | 20.1 N | 20.3 N | 20.6 N |
| 100 N asked | 24.2 N | 25.6 N | 29.5 N | 39.9 N | 50.1 N |
| One finger alone, 100 N asked | 76 N | | 92 N | 126 N at 140 mm | |

On parts of 140 mm or more the strongest grip is more than the plastic may hold for hours, so bit 7 of register 2007 comes after half an hour (simulated).

Nobody has measured how stiff its fingers are. With 40, 50, 90 and 130 N/mm the first touch with the gentle speed is at most 0.8, 0.8, 3.9 and 7.9 N harder than asked, and the shown force is at most 1.6, 1.8, 2.6 and 2.6 N off (parts of 5 to 140 mm). The strongest grip on a 148 mm part shows 4 N too much. If one of its three springs is missing, homing refuses with detail 14.

## Weak spots

1. **An open hand can still snap shut while the 24 V are on**, if the motor lets go: a motor fault, a broken CAN cable after the timeout of the motor, a crashed or restarted board. The brake then waits until the motor side is above the 24 V. Then a finger ends with <!--=rail.snap_speed_mm_s-->277<!--/--> mm/s after <!--=rail.snap_time_s-->0.26<!--/--> s (Rail), <!--=link.snap_speed_mm_s-->348<!--/--> mm/s after <!--=link.snap_time_s-->0.18<!--/--> s (Link) or <!--=iris.snap_speed_mm_s-->439<!--/--> mm/s after <!--=iris.snap_time_s-->0.24<!--/--> s (Iris), calculated for test T06. The printed teeth of OLGA Iris can break then. A parked OLGA Link stays open. So park, open OLGA Iris only as far as you need, and keep hands away.
2. **If the brake does not work** (broken, not fitted, or the motor does not feed its plug without power), a power cut slams the fingers of OLGA Rail together with about 900 mm/s and 62 N. So the first test is with weak springs and without any power, [T06, stage 1](../../dev/tests/protocols/2_brake_and_size.md#t06-closing-without-power), before the other springs go in and before the first homing.
3. **The springs push energy back into the 24 V line while closing**: up to 1.9 J (Rail) or 1.3 J (Link) for each stroke, and none on OLGA Iris. The controller closes slowly enough, so that the brake has nothing to do. `BRAKE_WATTS` in `src/board.h` gives a part of the speed back.
4. **The heat numbers are a simple calculation.** Nobody has measured the motor in its plastic body.
5. **A broken spring holds nothing** when the power fails. Homing measures the springs, and `status` shows them.
6. Force is calculated from current. Below about 10 N, friction is as large as the force. Wide parts on OLGA Link: up to 8 % too high above 134 mm.
7. **Very soft pads on OLGA Rail:** its closed stop stands 1.6 mm of opening behind the pads. Pads that give way further are pressed with only about 3 N when it closes on nothing. A strong grip on a thin part also ends on that stop, because the fingers bend: below about 2 x force / 20 N/mm less 1.6 mm (Rail) or 2.7 mm (Link) of width. 60 N on 3 mm then give 47 N on OLGA Rail and 57 N on OLGA Link, and `limited` says so (simulated).
8. OLGA Rail uses 339 of 360 deg. Pads that meet more than 5 mm late are refused at homing, because the angle could then be read a whole turn wrong. A motor that was taken off and mounted again is not noticed: home it.
9. **Soft fingers and thin parts:** the opening is corrected by the bending of the fingers, `fingerStiffness` in `controller.h`. Fingers of 9 N/mm instead of 20 can hold a part of 8 mm and still report that they closed on nothing. The 50 N/mm of OLGA Iris come from a strength calculation. Measure the stiffness.
10. **A motor that moves to another hand keeps the old homing.** Home again after every change.
11. This is not a safety function.

## Tuning, in this order

First do the steps in [README.md](README.md#2-first-start-step-by-step). Clear bench, current-limited supply, hand on the power switch. The numbers are in `struct Tuning` in `lib/grip_control/src/controller.h`.

1. After homing compare friction and springs in `status` with the drawing. More than 30 % off means something rubs.
2. Move slowly, then faster. If it hums, lower `bandwidth` to 60. If it stops falsely, raise `contactForce` by 1 N at a time. That also raises the smallest force it can grip with.
3. Press on a load cell at 10, 30 and 70 N, with OLGA Iris at 10 and 20 N. `scale` = 100 x force on the gauge / force shown. Repeat with a 130 mm block on OLGA Link.
4. Close on the load cell at 25, 50 and 100 mm/s with 10 N. Peak divided by speed is the new `peakPerSpeed`.
5. Grip a 60 mm block with 100 N for an hour (OLGA Iris then gives about 27 N) and watch the heat line in `status` and the temperature of the plastic next to the motor. It should not get above 60 °C. If it does, `for_ever_Nm` in the motion file is too high.
6. Silent data line: `silent 1000`, in a [trial without springs](README.md#c-first-run-without-springs) and on [foam with springs](README.md#g-move-and-grip) (T07 C5). Then pull the robot cable off the supply, moving and gripping. Compare with the table above. Do not pull the motor plug: it carries 24 V and data together.

## Needs the real motor

- **Which way the angle counts.** The command `direction` learns it on every motor. Write down what the first one says.
- **What the motor does after its timeout.** The manual names the setting but not the effect. It decides if a grip survives a broken CAN cable. The command `silent 1000` shows it: the board sends nothing for 1 s and says if the motor went on, held or let go. In the trial without springs a motor that goes on keeps turning. With springs a motor that holds, and one that goes on with its last command, both stand, and one that lets go is pulled shut. So do both. The simulated motor knows all three, and the test passes with each. The line is never cut on a hand with springs without the question: in a trial the board goes silent only while the hand opens, and 0.3 N m cannot open it against all its springs. If only weak springs are in and they close the fingers, the board brakes after about 5 mm/s (simulated). A new command, another fault, or a motor that stops talking ends the silence.
- **Does the dead motor brake?** The brake of the board only works if the turning motor feeds its own supply plug.
- **Is the torque field of a command in N m or in A?** The manual says both. Do [test T04](../../dev/tests/protocols/1_before_power.md#t04-torque-of-the-motor-against-its-current) before the first homing, see [FIRST_MOTOR_DAY.md](FIRST_MOTOR_DAY.md).
- **Position range:** the table of the manual says 12.56 rad, its examples fit 12.5. Homing measures it if the motor then stands more than 2 rad from its own zero, and `status` shows what it uses. So check it once, and write the true one into `ak45_can.h`.
- How long does the motor take to start after power on? Activation waits for it, up to 3 s (`MOTOR_START` in `controller.cpp`).
- Is the angle absolute within one output turn after power on? The one-turn rule above depends on it, and so does recognizing a parked hand.
- Do status frames arrive at 500 Hz while MIT frames are being sent? Does the boot frame come after every start?
- How is a motor fault cleared: by disable, by a new command, or only by power off?
- Real torque per ampere, friction and cogging, cold and warm.
- Noise of the current and speed signals: `log 10` at rest and at 10 mm/s.
- Supply current at 1 and 2 N m, and the voltage limits of the driver.
- Temperature of the housing after an hour at 1 N m. The driver reports only its own board.

Source of the frames: CubeMars, *V3 Drive Software User Manual* V1.0.1. Motor data: the maker's product pages, read on 2026-12-25.
