# OLGA board, reference

For people who change the board, the firmware or the hand around it. You do not need this page to build. [Back to the board](../README.md)

- [What it does](#what-it-does)
- [Plugs and wires](#plugs-and-wires)
- [CAN end resistor](#can-end-resistor)
- [For the firmware](#for-the-firmware)
- [Which parts for which gripper](#which-parts-for-which-gripper)
- [Size](#size)
- [Design notes](#design-notes)
- [Files](#files)

## What it does

```mermaid
flowchart LR
  R[Robot cable] -- 24 V --> T[Thermal fuse in the lead]
  T --> P[Plug J1, fuse and diode]
  P -- 24 V --> M[Motor plug J2]
  P -- 24 V --> C[5 V converter]
  C -- 5 V --> X[XIAO]
  R <-- RS485 --> S[RS485 chip]
  S <--> X
  X <--> K[CAN chip]
  K <-- CAN --> M
  M -- motor pushes back --> B[Brake]
```

Follow the 24 V from the robot plug: it goes through a fuse and a diode to the motor and to the 5 V converter. The XIAO sits between two data lines, RS485 to the robot and CAN to the motor. The brake hangs on the motor side and works without the XIAO.

* **Protection:** a fuse that resets itself, a diode against swapped supply wires and against current back into the robot, a clamp against voltage spikes. A one-time [thermal fuse](THERMAL_FUSE.md) in the robot lead cuts the 24 V when the brake resistor gets too hot.
* **Measuring:** the XIAO reads the robot voltage and the current in the brake.
* **One button and one LED.**
* **Four spare pads (J3)** for an angle sensor (AS5600) or a touch sensor. They stay empty for now.

## Plugs and wires

J1 and J2 are JST XH and stand upright along the left edge, the plug comes from above. They have 4 and 6 pins, so no plug fits the wrong header. The square pad is pin 1. It is the pin closest to the lower edge on both, so **the motor plug counts from the bottom**.

* **Motor plug:** on the maker's photo red (+24 V) is the pin far from the two CAN pins, and other motor drivers with this plug have it there too. That is a good guess, no proof. Measure it, [step 6](../README.md#first-power-on-step-by-step).
* Motor lead: 22 AWG, two wires side by side for 24 V and two for GND, CAN pair twisted. Length from the motor plug to the plug of the board: 100 mm for OLGA Link, 50 mm for OLGA Rail and OLGA Iris. A longer lead does not fit into the body.
* Sensor: the AS5600 board runs on 3.3 V. Its DIR pin goes to GND. The pull-ups (R4, R5) are on this board. Solder its wires into the pads of J3 and tie them down.
* Hold each cable with a tie on the gripper body, above the plugs. The contacts must not carry the pull.
* The wires leave both plugs straight upwards. Above the pins at least 15 mm are free, that is 5 mm above the plug: enough for one narrow bend of 22 AWG wire. Do not lay them over the middle of the board: in OLGA Rail and OLGA Iris the motor sits 13.1 mm above it. Only the two wires of the [thermal fuse](THERMAL_FUSE.md) have to go there, laid flat. Do not lead the wires of J1 down past pin 1 either: the rear door of OLGA Link stands there, 12.8 mm above the board.
* **When to plug in.** In every hand push J1 and J2 in while the board is still outside. A plug needs about 5 to 6 mm of lift (estimated), more than there is over J1 in the finished OLGA Rail and OLGA Iris.

## CAN end resistor

The maker does not say if the motor has its own. Measure between the two CAN pins of the motor, without power:

| Motor alone | JP3 | Motor and board together |
|---|---|---|
| open | on | 120 ohm. Works with a short lead, but note it |
| about 120 ohm | on | 60 ohm, right |
| about 60 ohm | off | 60 ohm, right. With JP3 on it would be 40 ohm |

## For the firmware

| Pin | Net | Note |
|---|---|---|
| D0 | brake current | an input, it only watches. 1 V per A. A fast close gives 0.3 to 0.6 V, a close of 1.35 s about 0.1 V or less. After a power cut the XIAO has no power, so there is nothing to read. A pulled cable or a sudden dip of the robot voltage gives a very short pulse up to the top of the range, so read it twice. A steady voltage while the motor rests means that Q1 leaks. A Q1 that is shorted fully takes the power of the XIAO away, so then the only sign is that RS485 is silent. 0 V in a 0.6 s close means that Q1 is open. With a leaking or shorted Q1 do not count on the fuses: F1 trips only above about 2.7 A, many robots limit their port below that, and the thermal fuse on R11 does not notice a leaking Q1. R11 or Q1 gets very hot, so send an error and switch the tool power off |
| D1 | robot voltage | divided by 11, like on the stepper board. It sits **in front of** the diode, so it drops at once when the robot power goes. 24 V reads 2.18 V |
| D2, D6, D7 | RS485 send, TX, RX | U4 lets RX float while it sends, so switch on the pull-up of RX |
| D4, D5 | SDA, SCL | 4.7 k pull-ups on the board |
| D8, D10 | CAN TX, CAN RX | the CAN chip has its own pull-up on TX, so there is no resistor for it on the board |
| D9 | button and LED | the button shorts this pin to GND, so the firmware may only pull it low or let it float |
| D3 | free | on the spare pad U14 |

`BRAKE_WATTS` in `software/firmware_ak` stays 0 until test step 7 has passed. Then it may go up to 1, or 0.5 in a warm room. `PIN_BRAKE` is D0. The brake works without it: the firmware only reads the current there and reports a fault when it does not end.

## Which parts for which gripper

| | Fit | Leave out |
|---|---|---|
| Gripper with strong closing springs: **all OLGA hands** | everything | nothing |
| Gripper without them | all other parts | the brake group **Q1, R9, R10, R11, Z1**. No wire or bridge is needed in its place |
| No angle sensor and no touch sensor (normal for now) | all other parts | R4, R5. J3 has no part |

## Size

The heights of all parts are in the [tables of the board page](../README.md#all-parts-holes-and-wires).

* **Below the board:** 2 mm with the legs cut, 1.9 mm for the legs that stay as they are. The limit is 3.0 mm.
* **USB:** the middle of the socket is 26.3 mm up the right edge and about 10 mm above the board. A USB plug is thicker than the socket and reaches about 13.2 mm, but outside the board edge and only while you flash.
* **Plugs and cables:** J1 and J2 stand at the left edge, from 3.4 to 9.2 mm inside it and from 11.2 to 41.3 mm above the lower edge. With the plug in they are 9.8 mm high, and the wires go straight up from there. No plug, wire or part looks over any edge.
* **Room in the hands:** the least air is 1.5 mm, between the XIAO and the motor of OLGA Rail and OLGA Iris. The test in `check.py` asks for 0.8 mm. Sideways the closest part is Q1, about 0.9 mm from the cam disc of OLGA Link. It is only as good as the CAD files of 2 January 2027: if a hand changes, run `mechanical/common/board_room.py`, copy `room.csv` here and run the check again.
* **Corners and side edges:** no part within 4 mm of an M2 hole, nothing that stands on the board closer than 3.4 mm to the left or right edge. So the board can slide in between ledges and rails. The USB socket ends about 1.3 mm inside the edge, 7 mm above the board. No solder joint sits closer than 4.7 mm to the left and right edge.
* **Button** at 57.9 / 11.0 mm and **LED** at 55.3 / 6.0 mm, measured from the lower left corner. The bodies have no opening for them.
* **Screws:** four M2 on 66.0 x 46.4 mm, as on the stepper board.

## Design notes

Checked by calculation and by reading the files back, not by measurement.

* **Why R11 is not a fuse itself.** R11 already has a coating that does not burn (Yageo KNP, equal to UL 94 V-0). A fuse resistor of the same size (Yageo FKN) needs about 36 W to open within a minute. The thermal fuse opens by heat, so it also works with a weak supply.
* **Eight wire links.** The A and B swap block needs one crossing, the motor CAN lines cross the robot lines A and B, and three more wires feed 5 V, 3.3 V and CAN TX around the two chips. All can be printed as copper for no extra money on a PCB, see [ORDER.md](../jlcpcb/ORDER.md).
* **Why the motor plug counts from CAN H to 24 V.** With 24 V at the upper end, the power parts stay together above the signal lines. The other order was tried too: the search for a layout stayed at 8 to 12 crossings, with this one it reached none.
* **Why J3 is only four pads.** An upright 5-pin plug was tried at the lower left, at the upper right and beside the XIAO. The search left at least 12 crossings each time, with four pads it reached none.
* **At boot:** the RS485 driver is off (R3) and the CAN chip is quiet (its own pull-up). The boot text of the ESP32 on TX does not reach the bus.
* **Highest supply voltage: 28 V.** D2 may start to conduct at 28.5 V. Short spikes are its job, but a steady 30 V would overheat it. The robots give 24 V.
* **Dips:** the logic keeps working down to about 7 V at the plug (the converter needs 6.5 V). A sudden dip to 18 V lets Q1 empty C1 down to about 21 V, some 6 to 20 mJ. That is harmless.
* **Fuse:** F1 holds 1.35 A at 20 °C and about 0.9 A at 60 °C (estimated). Once tripped it stays hot and open until the power goes off, then it closes again. So it cannot end a fault for good, the thermal fuse in the robot lead can. The motor takes 0.6 A steady and 2 A for 1 s. The fuse does not protect the port of the robot: a UR3e gives 0.6 A, and 2 A only for 1 s, and the plug of the CR3 is made for 1 A. The current limit in the firmware has to keep to that. As a second limit behind it, set the phase current of the motor to 2.3 A in the maker's PC tool.
* **Reversed supply:** D1 keeps it away from the motor and the converter, and Z1 protects Q1. About 5 mA would flow out of pin D1 of the XIAO, and the RS485 wires would sit far below the board's GND. That is why the modules and the JP1 shunts go in last.
* **24 V and logic:** no logic pad sits in the hole next to a 24 V pad.
* **Copper:** 1.5 mm for 24 V, GND and brake (3.2 A for a 10 °C rise), 0.8 mm for signals.

## Files

| Folder | What is in it |
|---|---|
| `../design/board.py` | the single source: parts, hole positions, nets, tracks, wires |
| `../design/make.py` | writes the KiCad, JLCPCB and `docs/` files below from `board.py` |
| `../design/step_pictures.py` | draws the step pictures of the two build pages and fills their tables |
| `../design/check.py` | reads the written files back and checks them. `--selftest` proves that it finds faults |
| `../design/brake_sim.py` | the calculation behind the brake |
| `../design/room.csv`, `../design/room.png` | free height above the board in all three hands, from the CAD files. x and y count from the middle of the board |
| `kicad/` | KiCad 8 project: schematic, board, own symbols and footprints |
| `jlcpcb/` | Gerber zip to upload, part list, positions, and [ORDER.md](../jlcpcb/ORDER.md) with the options to pick |
| `docs/` | pictures and [wiring_table.csv](wiring_table.csv) |

To change the board, edit `../design/board.py`. Then run `make.py`, `check.py` and `step_pictures.py` in `../design/`. You need Python 3.12 and `pip install numpy scipy shapely matplotlib gerbonara pillow`.
