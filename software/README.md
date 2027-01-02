# Use a hand

You have a built OLGA Link, OLGA Rail or OLGA Iris. This page takes you to its first grip. Still building? Go to the [first start of a new hand](firmware_ak/README.md#2-first-start-step-by-step).

> [!WARNING]
> - **Springs close the fingers, also without power.** Hands out, and nobody under the hand.
> - **Red is GND, gray is +24 V.** Never 24 V together with a normal USB cable, it can burn the board.
> - **No answer for 4 s, or `BRAKE BROKEN`:** switch the 24 V off at once.
> - **Not a safety device.** This software has only driven simulated hands so far.

## The first 10 minutes

Ask the builder: board and brake tested, hand homed? If not, [do that first](firmware_ak/README.md#2-first-start-step-by-step).

**1. Connect.** Use a bench supply, 24 V, limit 1.5 A. Look for these pins on the round M8 plug of the hand:

- pin 5, gray: **+24 V**
- pin 8, **red: GND**
- pin 1, white: RS485 A, and pin 2, brown: RS485 B
- pins 3, 4, 6 and 7: not used, each one insulated

Measure 24 V from pin 5 to pin 8 **before** you connect the hand.

**2. Load the firmware,** only if the builder has not. 24 V off, hand closed and empty, USB cable in, then in PowerShell:

    cd software/firmware_ak
    pio run -e xiao_esp32s3 -t upload

This needs [PlatformIO](firmware_ak/README.md#1-flash-it). A second upload needs [one more command](firmware_ak/README.md#1-flash-it).

**3. Grip.** Connect the PC with a USB to RS485 adapter, or a USB cable with its **5 V wire cut**. You need Python 3.10 or newer. In the main folder:

    pip install -e software/host
    cobot-gripper ports
    cobot-gripper -p COM5 status        # must not say "home it first"

```python
from cobot_gripper import Gripper

with Gripper('COM5') as g:                  # your port
    g.activate()
    g.open(70)                              # 10 mm wider than the block
    input('Put a soft block of 60 mm between the pads, with pliers. Then press Enter ')
    print(g.close(force=20).holding)        # True = it holds the block
    input('Hold the block with pliers. Then press Enter ')
    g.open(70)
    g.park()                                # always before you switch the 24 V off
```

## Then: what do you use?

| I use | Go to |
|---|---|
| Python or the command line | [host](host/README.md) |
| a Universal Robots arm | [robot/ur](robot/ur/README.md) |
| a Dobot CR3 | [robot/dobot_cr3](robot/dobot_cr3/README.md) |
| ROS 2 | [ros2](ros2/README.md) |
| another robot or PLC with Modbus RTU | [registers](registers/README.md) |
| no hand yet, only this PC | [simulated hand](host/README.md#without-a-hand) |

## What has only been simulated

Everything. [What was tested, and how](day/README.md).

## Change the software

- [firmware_ak](firmware_ak/README.md): the program on the board. [CONTROL.md](firmware_ak/CONTROL.md) explains the motor control, [DETAILS.md](firmware_ak/DETAILS.md) the pins and the code.
- `python software/test.py` runs all quick tests and names the tools that are missing. The long one is [a whole day](day/README.md).
- [Open questions about the motor](firmware_ak/FIRST_MOTOR_DAY.md): what nobody knows yet.
- [firmware](firmware/README.md) belongs to the first design with a stepper motor. You do not need it.
