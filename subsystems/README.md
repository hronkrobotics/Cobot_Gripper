# How the hands work, part by part

> **Status: designed, not built, not tested.** Every number on these pages is calculated or simulated.

OLGA is a family of two robot hands. **OLGA Link** moves its fingers on arms. **OLGA Rail** slides them on rails. Only the drive in the middle is different. Fingers, motor, board, programs and the plate on the robot are the same.

[Front page](../README.md) · [Build one](../START_HERE.md) · [Safety](../SAFETY.md) · [All decisions](../docs/decisions.md)

![OLGA Link on the left, OLGA Rail on the right](../docs/img/both_hero.jpg)

## The whole system

```mermaid
flowchart LR
  robot[Robot or PLC] -->|24 V and commands| board[OLGA board]
  board -->|power and CAN| motor[Motor]
  motor --> drive[Drive: cam or gear]
  springs[Springs] -->|always close| drive
  drive --> fingers[Fingers]
  fingers --> part[Part]
  motor -->|angle and current| board
```

The robot sends a command, the board turns it into a motor torque, and the drive turns that into a push of the fingers. The springs help to close and hold the part when the power is gone.

The body is not in the chart because everything sits in it. It carries the forces from the fingers back to the robot.

## Which page answers what

| Subsystem | What it does | Page |
|---|---|---|
| Drive of OLGA Link | a cam disc swings two arms per finger, and holds the open hand without power | [drive_link.md](drive_link.md) |
| Drive of OLGA Rail | one gear pushes two jaws apart on ball bearing rails | [drive_rail.md](drive_rail.md) |
| Body and foot | holds everything, carries the force to the robot, takes the heat of the motor away | [body_and_foot.md](body_and_foot.md) |
| Fingers | touch the part; hard, long or soft, one screw each | [fingers.md](fingers.md) |
| Electronics and power | board, brake, cable, 24 V | [electronics_and_power.md](electronics_and_power.md) |
| Firmware and control | grips with a chosen force, watches for faults | [firmware_and_control.md](firmware_and_control.md) |
| Robot interfaces | how a robot, a PLC or a computer talks to the hand | [robot_interfaces.md](robot_interfaces.md) |
| Camera | optional camera on the foot | [camera.md](camera.md) |
| Simulation and tests | what was calculated, and how to measure the real hand | [simulation_and_tests.md](simulation_and_tests.md) |

## Which hand for what

Take OLGA Link for deep bins and for a hand that waits open. Take OLGA Rail for small parts on a table and for a short hand. All numbers side by side, and the limits of each hand: [front page](../README.md#which-hand-for-which-job).
