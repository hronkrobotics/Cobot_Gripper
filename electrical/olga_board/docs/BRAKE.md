# The brake on the board

You do not need this page to build or use a hand. [Back to the board](../README.md)

> Everything here is calculated, nothing was measured. The board is not a safety device: make your own [risk assessment](../../../SAFETY.md).

## How it works

When the springs push the jaws shut, the motor turns as a generator. The transistor Q1 compares two voltages: the 24 V of the motor, and the robot voltage in front of the diode D1. As long as the robot feeds the motor, the motor side is lower and Q1 is off. When the motor pushes back, its side rises above the robot side by 2 to 4 V (the threshold of Q1) and Q1 turns the current into heat. R1 and R2 pull the robot side to zero when the robot is off or its cable is out. So the brake needs no processor and no robot power.

## What it does not stop

If the robot power stays on and only the motor stops holding (a fault in the motor driver, a lost CAN lead, a crashed program), Q1 waits until the motor side is above 24 V. Then the jaws snap shut in about 0.2 to 0.25 s, with about 0.3 m/s per jaw at the end (calculated). Q1 survives it (about 4 J). So the firmware must not simply switch the motor off with open jaws.

## When Q1 breaks

Shorted: the 24 V sit on R11, the board goes dark and RS485 is silent. R11 gets very hot, because 1.3 to 2.6 A put 2 to 7 W into a 1 W resistor. The diode D1 and the fuse F1 get warm too. The jaws still close slowly. F1 trips only when the robot can give more than about 2.7 A. It cools when the power goes off, and at the next power-on the heating starts again. The [thermal fuse](THERMAL_FUSE.md) on R11 should end this for good. Do not wait for it: switch the tool power off. Open: nothing shows in normal use, but the brake is gone and the jaws snap at the next power cut (about 0.33 m/s per finger on the Rail and 0.42 m/s on the Link, only D2 holds). Step 5 of the [first power-on](../README.md#first-power-on-step-by-step) finds an open Q1. Repeat it when something hit the board.

## What nobody has measured yet

* That the motor really feeds its own supply plug through its driver when it is dead. The whole calculation rests on this. Step 7 of the [first power-on](../README.md#first-power-on-step-by-step) finds out.
* The real threshold and heat of Q1.
* How fast the voltage in front of D1 falls when the robot switches off with the plug in.
* The highest supply voltage of the AK45-10. It is not published. Another study in this project uses 28 V. Without the brake group the board can reach 30 V, or 32.5 V with a D2 at the end of its tolerance.
* Plus and minus of the motor plug, the CAN end resistor in the motor, and the size of its input capacitor.

## The numbers

Calculated with `../design/brake_sim.py`, springs of 60 N per jaw open and 25 N closed, 70 mm travel. That is a little above the strongest choice in the project notes (58 N):

| Power cut with open jaws | Time to close | Speed at the end | Highest voltage |
|---|---|---|---|
| no brake | 0.13 s | 969 mm/s | 101 V |
| clamp diode D2 only | 0.24 s | 307 mm/s | 30.6 V, up to 32.5 V with a D2 at the end of its tolerance |
| **this brake**, threshold 1.2 / 2.2 / 4.0 V | 1.61 / 1.32 / 1.00 s | 36 / 46 / 63 mm/s | 1.8 / 2.8 / 4.6 V |
| relay contact with 3.3 ohm | 1.44 s | 34 mm/s | 3.4 V |

A second, separate calculation with three motor phases and six diodes gives 49 to 69 mm/s and 0.9 to 1.2 s for thresholds of 2 to 4 V, and 78 mm/s in its worst case (warm motor, weak transistor, no friction).
A third one takes the real springs and drives from the `motion.json` of each hand. With thresholds of 2 to 4 V a finger ends with 45 to 66 mm/s after 1.3 to 0.9 s on OLGA Rail, and with 65 to 90 mm/s after 0.8 to 0.6 s on OLGA Link. On OLGA Iris it ends with 62 to 92 mm/s after 1.4 to 1.0 s. The other pages of the project give one time, <!--=rail.shut_time_s-->1.22<!--/--> s (Rail) and <!--=link.shut_time_s-->0.73<!--/--> s (Link, from 130 mm): that is a second calculation (`dev/tests/expected_calc.py`) for a transistor in the middle, 3 V, while this page shows the spread of the transistor.

**No external brake resistor is needed.** One close puts 1 to 3.5 J into Q1, and that warms its metal by about 4 K. R11 takes less than 1 J. A bigger resistor on the motor plate would only move this heat. It would not make the jaws slower, because the threshold of Q1 sets the speed. It would also not help when the 24 V stay on. Keep its screw hole as a spare until test step 7 has passed.

**When the robot switches off and its plug stays in,** a capacitor inside the robot can hold the voltage in front of D1 for a while, because only R1 and R2 empty it. Q1 then waits for this voltage plus 3 V. If the motor lets go at 10 V (a guess), a finger ends with 53 mm/s for 10 uF in the robot and up to 150 mm/s for 1000 uF on the Rail, and with 74 to 200 mm/s on the Link. That is much slower than without a brake, but not a creep. Nobody publishes this capacitor, so step 7 has to show it.

| Fast close with the robot power on | Brake: highest voltage, heat in Q1 | Relay: highest voltage, heat in D2 |
|---|---|---|
| 0.40 s | 26.6 V, 3.7 J | 30.3 V, 3.8 J |
| 0.62 s | 26.5 V, 3.2 J | 30.2 V, 3.2 J |
| 1.35 s | 26.4 V, 1.7 J | 30.1 V, 1.7 J |

**Why the transistor and not a relay.** In the calculation both stop the snap equally well. But the relay is open while the robot power is on, so in normal use every fast close goes into the clamp diode D2 at 30 V. A small signal relay would also have to carry the motor current through 1 A contacts, and its coil makes heat all the time. The transistor covers both cases and has no moving part.

Q1 has no heat sink. 1 W on average is the most, that is one 0.62 s close every 3.5 seconds. Free in the air it gets about 60 K warmer than the air with 1 W (datasheet, 62.5 K/W). Lying in a closed body it is more: with a room of 40 °C the chip reaches 110 to 155 °C at 1 W and 80 to 110 °C at 0.5 W (estimated, its limit is 175 °C). So stay at 0.5 W in a warm room until the test has shown the real number.

**The first pulse.** In the moment the robot cable is pulled, C1 and the capacitor inside the motor empty through Q1 and R11: about 21 A for some tenths of a millisecond, 25 to 80 mJ (calculated, the motor's capacitor is a guess). That is 460 W, more than a 1 W film resistor may see (Vishay PR01: about 200 W for 0.1 ms, read from the curve in its datasheet). So R11 must be **wirewound**. Yageo tests this type with ten times its power for 5 seconds.

## Known limits and the next board version

* **An open hand can snap shut while the 24 V are on.** It takes about 0.2 to 0.3 s. A restart of the board, a broken CAN wire or a fault in the motor driver can cause it. Nothing on this board stops it. Keep your hands out of an open hand that has power.
* **Planned for the next version:** a switch in the 24 V line, in front of the point that Q1 watches. A steady pulse of the XIAO on the free pin D3 keeps it on. When the XIAO or the CAN bus goes silent, the pulse stops, the switch opens, and the brake works as if the robot plug were pulled. The XIAO gets its supply from in front of the switch, so it stays awake. It will be designed after the bench test [T02, line A1](../../../dev/tests/protocols/1_before_power.md#t02-motor-alone) has shown that a dead motor feeds its own plug. Without that the switch would be useless.
* **A dead brake does not show in normal use.** When Q1 is open, the hand works as always and snaps at the next power cut. So stage 2 of the brake test [T06](../../../dev/tests/protocols/2_brake_and_size.md#t06-closing-without-power) belongs to the regular service, every 10,000 cycles. Do it also before the first use after every repair and after a hard knock.
* **The thermal fuse works once and only for R11.** See [what it does not do](THERMAL_FUSE.md#what-it-does-not-do).
