# Robots

| I have | Go to |
|---|---|
| a Universal Robots arm | [ur](ur/README.md): URScript or Python |
| a Dobot CR3 | [dobot_cr3](dobot_cr3/README.md): Lua or Python |
| an arm with ROS 2 | [ROS 2](../ros2/README.md) |
| another robot or PLC with Modbus RTU | [registers](../registers/README.md): id 9, 115200 baud, 8N1 |

> Designed, not built: tested only against simulators on a PC, never on a robot. Not a safety device. [All warnings](../README.md)

Try both programs without a robot and without a hand, in the main folder:

    pip install -e software/host
    python software/robot/ur/ur_gripper.py --fake link
    python software/robot/dobot_cr3/dobot_gripper.py --fake link

## The same rules on every robot

1. **Home the hand on a PC first,** once: [homing](../host/README.md#homing). Robot programs never do it, because somebody must look at the fingers.
2. **After every power on call activate.** A held part stays held.
3. **Ask for the status while the fingers move.** After 1.25 s of silence the hand stops. A grip stays a grip. The functions here do it for you, and they wait half a second after the first touch, until the full force is there.
4. **Park before you switch off,** and before a long break. OLGA Link then stays open without power, OLGA Rail closes.
5. **Look at the warnings.** `limited` means less force than asked. A strong grip gets weaker when the motor is warm, 60 N can stay for hours.
6. **No answer for 4 s, or a brake fault (detail 15): the tool 24 V must go off.** Nobody commands the motor any more, or a resistor on the board gets very hot. The UR script and the Lua script switch it off themselves. A Python program on a PC cannot, it tells you to do it at once. A normal answer takes some ms, and a board that hangs restarts within the 4 s.
7. **OLGA Link: the tips move about 20 mm toward the robot when it opens fully.** Teach the pose for the width of the part, see "Fingertips" on both pages.

## Where an open hand may wait

<!-- numbers, written by make_geometry.py in software/host, do not edit -->
- **OLGA Rail** holds itself open with the motor. Let it wait at 90 mm or less, there it never gets too warm. Go to 140 mm only for the moment you need it.
- **OLGA Link** parks when it is told to open to 140 mm. The motor then lets go, and the hand may stay open as long as you like. Not parked it may wait at 58 mm or less.
<!-- end of numbers -->
