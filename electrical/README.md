# Electronics

The controller board that sits inside the hand. You need this folder to build a hand.

> **Status: CAD and design complete, initial prototyping underway.** Voltages, currents and times are calculated or come from datasheets.

![The OLGA board from above](olga_board/docs/board_top.png)

One small board fits all three hands. All parts have legs that go through holes, so you can solder it at home. Every part sits in the same hole on the PCB and on perfboard.

| I want to | Go to |
|---|---|
| **solder the board** | [on a PCB](olga_board/BUILD_PCB.md) or [on perfboard](olga_board/BUILD_PERFBOARD.md) |
| order the bare PCB | [order page, field by field](olga_board/jlcpcb/ORDER.md) |
| buy the parts | [parts for the board](../bom/BOARD.md) |
| know the plugs, or connect it for the first time | [the board](olga_board/README.md) |

For people who change the board: `olga_board/design/board.py`, then `make.py` and `check.py` beside it. KiCad files are in `olga_board/kicad`, the wiring is also a [table](olga_board/docs/wiring_table.csv), and there is a [3D model](olga_board/3d/README.md).

`stepper_board` is the [board of the first design](stepper_board/README.md) with a NEMA 17 motor. It does not fit these hands: it has no CAN port and no brake.
