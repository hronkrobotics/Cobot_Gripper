# First day with a real motor

Nobody has done this yet, and nobody knows these answers. Tick them off and write what you find into [CONTROL.md](CONTROL.md#needs-the-real-motor). It goes with the [first start of a new hand](README.md#2-first-start-step-by-step).

## Before anything turns

- [ ] Steps 1 to 6 on the [board page](../../electrical/olga_board/README.md#first-power-on-step-by-step). `status` shows about 24 V and a brake current of 0.00 A.
- [ ] Phase current limit 2.3 A and bus current limit 1.5 A in the maker's PC tool, and read back.

## Motor alone, no fingers

- [ ] Plus and minus at the motor plug, measured before it is plugged in. Swapped wires kill the motor.
- [ ] Which way does the angle grow? See [part 2, B5](README.md#2-first-start-step-by-step). In the first trial the hand must close first.
- [ ] Do 500 messages per second arrive, also while the board sends?
- [ ] How long after power on does the motor start to talk? The firmware waits 3 s.
- [ ] Is the angle the same after 24 V off and on? The firmware relies on it within one turn of the output.
- [ ] Is the end of the position range 12.5 or 12.56 rad? The manual says both.
- [ ] What does the motor do when its data line goes silent: let go, hold, or go on? The motor has one plug for 24 V and data, so do not pull it. Type `silent 1000` in the trial without springs, and later on foam. **This decides if a part survives a broken cable.**
- [ ] How is a motor fault cleared? Does the motor brake without power?
- [ ] Longest control cycle, with `version`. On an ESP32-C3 it must stay below 800 us.

## With fingers, no hands near them

- [ ] Noise of current and speed: `log 10`, standing still and moving slowly. This decides if it stops falsely.
- [ ] Homing: 13 to 19 s in the simulation. Does it find the springs between 0.7 and 1.3 x the drawing?
- [ ] OLGA Link: `goto 140`. Does `status` say `parked`, with no motor current? 24 V off: does it stay open, also when you knock on the table? On again and `on`: does it know that it is parked?
- [ ] Robot cable pulled at 100 mm, all springs in: do the fingers creep shut? This is stage 2 of [T06](../../dev/tests/protocols/2_brake_and_size.md#t06-closing-without-power). Stage 1, with weak springs and without any power, comes **before the first homing**: homing does not work with weak springs.
- [ ] 24 V off while holding a block, and `silent 1000` on foam (T07 C5).
- [ ] Highest voltage on the 24 V line when it closes fast or stops hard. Above 28 V brake more gently.
- [ ] Real force on a scale at 10, 30 and 70 N, then `set scale`.
- [ ] Peak at the first touch at 25, 50 and 100 mm/s, on a load cell.
- [ ] Supply current while closing and holding.
- [ ] Heat: 60 N for an hour, then 100 N until the force gets less. Housing temperature every five minutes, next to the heat in `status`. The housing must stay below 60 °C, else the heat numbers of the CAD are wrong.
- [ ] Waiting open: OLGA Rail one hour at the widest waiting opening (`status` shows it). Does it stay below the heat warning?
- [ ] Brake current in `status` while it moves and brakes: 0.00 A except for short moments. If the brake fault comes for no reason, do not switch it off. Tell the firmware people.

## Before it goes on a robot

- [ ] Weigh the gripper with its robot plate, and balance it on an edge to find the center of mass. Compare with `cobot-gripper load link` or `rail`, then enter the measured numbers into the robot.
- [ ] Measure the tips closed and fully open. OLGA Link: they move about 20 mm toward the robot when it opens.
- [ ] With the real robot, arm standing still: `park`, then the stop button. Does the hand stay open (OLGA Link)? Does the tool power really go off when the program asks for it?

Then the measuring sheets in [tests](../../dev/tests/README.md), and only then a robot.
