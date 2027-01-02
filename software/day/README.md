# What was tested, and how

No board, motor or robot has seen this software yet. Everything ran on a PC, against a simulated motor and simulated fingers.

| Part | Checked with | Not checked |
|---|---|---|
| Motor control, forces, times | a simulated motor, gearbox, springs and fingers | the real motor, its noise, real friction |
| Parking, closing without power | the same, friction is a guess | if a parked hand really stays open, how fast an open one closes |
| Heat of the motor | a simple calculated model | a thermometer |
| Broken brake on the board | a simulated current | the real board |
| Mass, center of mass, tips | calculated from the CAD | a scale |
| Board: pins, CAN chip, flash, timing | compiles for both boards | never ran on a board |
| Python | the real firmware with the simulated motor | a real cable |
| Dobot | a fake controller written from the manual, and a Lua interpreter | DobotStudio Pro, a CR3 |
| UR | a small URScript emulator made here | PolyScope, URSim, an arm |
| ROS 2 | stand-ins for the ROS functions | ROS itself |

## The quick tests

    python software/test.py

All tests of the firmware and the day below in one go, 15 minutes to an hour:

    python software/test.py --all --day

With `--save` behind it the numbers of tests go into `dev/tests/software_tests.json`. The result pages read them there.

## A whole day, played on the PC

`day.py` lets the real firmware talk to every program that can drive it: Python (RS485, USB, TCP), the Dobot program, the Lua script, the UR script and the ROS node. After each step it compares what the program believes with what the simulated fingers do.

    pip install pyserial pytest
    python software/day/day.py                  # all programs, all three hands, 10 to 45 minutes
    python software/day/day.py rail python      # only one

It needs a C++ compiler (g++ or clang++), and `lua` or `texlua` for the Lua script. The last line must be "Everything agrees." Run it after every change of the firmware, the registers or a robot script.

The day:

- power on, homing as the wrong type and as the right one, 50 picks
- a part that slips away, a robot stop, a cut data line of the motor, a hot board, low voltage, a noisy cable, two programs at once
- **parked:** open fully, 24 V off for half a minute, on again. OLGA Link must stay open, OLGA Rail and OLGA Iris must close slowly
- **24 V off at 100 mm:** the fingers close, the brake on the board slows them down
- **100 N for ten minutes:** the heat warning comes first, then the force gets slowly less, and the part stays. OLGA Iris gives about 27 N then and keeps them
- **100 N on a part of 138 mm:** the program must say so if it gets less than it asked for
- **24 V off while it holds a part:** the board is silent, so every robot program must stop with a clear message
- **brake fault:** the robot scripts must switch the 24 V off themselves, the PC programs must stop and say it
