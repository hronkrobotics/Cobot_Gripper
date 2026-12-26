# Robot side

Examples that drive the gripper from a robot. OLGA Rail and OLGA Link use the same programs, the board says which one it is. Designed, not built: tested only against simulators on a PC, never on a robot.

| Folder | For | Link to the gripper |
|---|---|---|
| [dobot_cr3](dobot_cr3) | Dobot CR3, controller firmware V3 | RS485 in the wrist, Python over TCP or a Lua script |
| [ur](ur) | Universal Robots e-Series, notes for CB3 | RS485 in the wrist, URScript or Python |

Try both without a robot and without a gripper:

    pip install -e ../host
    python dobot_cr3/dobot_gripper.py --fake
    python ur/ur_gripper.py --fake link

Any other robot that can send Modbus RTU works too: slave id 9, 115200 baud, 8N1, registers in [../registers](../registers/README.md).

The same rules everywhere:

1. **Home the gripper on a PC first**, once after the assembly: `cobot-gripper home rail` or `home link` ([../host](../host/README.md)). The robot programs never do it, because the fingers move at once and somebody must look at the pads.
2. **Wire by pin number.** In these M8 cables red is GND and gray is +24 V. Switch the tool voltage off before you plug the gripper in or out. If there is no reply, the jumpers JP1 on the board swap A and B.
3. **The springs close the fingers without power.** Off does not mean safe. After every power on call activate. A held part stays held. If the 24 V go away, **open fingers close**: a brake on the board slows them down. OLGA Rail takes <!--=rail.shut_off_s-->0.82<!--/--> to <!--=rail.shut_time_s-->1.22<!--/--> s from fully open, and OLGA Link <!--=link.shut_off_s-->0.49<!--/--> to <!--=link.shut_time_s-->0.73<!--/--> s from 130 mm, because fully open it parks. The long time counts when the cable is pulled, then a finger ends with <!--=rail.shut_speed_low_mm_s-->41<!--/--> to <!--=rail.shut_speed_high_mm_s-->60<!--/--> mm/s (Rail) or <!--=link.shut_speed_low_mm_s-->58<!--/--> to <!--=link.shut_speed_high_mm_s-->81<!--/--> mm/s (Link). Calculated, the board is not built yet. Keep hands out.
4. **Keep asking for the status while the fingers move.** After 1.25 s of silence the gripper stops. A grip stays a grip. The functions here do it for you.
5. **A grip needs half a second** from the first touch to the full force. The functions here wait for it.
6. **Park before you switch off or press the stop button on purpose**, and before a long break. Every example has a function for it. OLGA Link then stays open without power, OLGA Rail closes.
7. **Look at the warnings.** `limited`: less force than asked, the part is too wide for it or the motor is warm. Heat warning: a strong grip slowly gets weaker, from 85 % of the allowed heat. Plan heavy parts with 60 N, that can stay for ever.
8. **Brake fault, detail 15: switch the tool 24 V off at once.** A resistor on the board gets very hot. The scripts for the robot do it themselves. A Python program on a PC cannot do it on a Dobot V3, it raises `BrakeBroken` and somebody has to.
9. **No answer for 4 s: switch the tool 24 V off.** Nobody commands the motor any more then. A normal answer takes some ms, and a board that hangs restarts by itself after 2 s and gets 1.5 s to start: so one bad message or a restart is over before the 4 s end, and a longer silence is a real fault. The UR script and the Lua script switch the power off, stop the program with a message and never switch it on again by themselves. A Python program on a PC cannot do it: it raises `BoardSilent` and says what somebody has to do now. A held part then hangs in the springs alone, an open hand closes: [UR](ur/README.md#if-the-board-does-not-answer), [Dobot](dobot_cr3/README.md#if-the-board-does-not-answer).
10. **OLGA Link: the tips move about 20 mm toward the robot when it opens fully, and back toward the table when it closes.** Teach the pose for the width of the part, see "Fingertips" in both folders.

Where an open hand may wait:

<!-- numbers, written by make_geometry.py in software/host, do not edit -->
- **OLGA Rail** holds itself open with the motor. Let it wait at 90 mm or less, there it never gets too warm. Go to 140 mm only for the moment you need it.
- **OLGA Link** parks when it is told to open to 140 mm. The motor then lets go, and the hand may stay open as long as you like. Not parked it may wait at 58 mm or less.
<!-- end of numbers -->

This gripper is not a safety device.
