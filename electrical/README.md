# Electronics

**Build the board in [olga_board](olga_board/README.md).** It is one small controller board that fits both grippers, OLGA Rail and OLGA Link: 70 x 50 mm, through-hole parts only, one copper layer. You can order it as a PCB or solder the same layout on a 5 x 7 cm perfboard. Every part sits in the same hole in both versions.

**Status: designed, not built.** Voltages, currents and times are calculated or come from datasheets.

![The OLGA board from above](olga_board/docs/board_top.png)

| I want to | Go to |
|---|---|
| order the bare board | [olga_board/jlcpcb/ORDER.md](olga_board/jlcpcb/ORDER.md) |
| solder the board, step by step | [as a PCB](olga_board/BUILD_PCB.md) or [on perfboard](olga_board/BUILD_PERFBOARD.md) |
| understand it, or connect it for the first time | [olga_board/README.md](olga_board/README.md) |
| buy the parts | [bill of materials](../bom/README.md#controller-board) |
| see the wiring as a table | [olga_board/docs/wiring_table.csv](olga_board/docs/wiring_table.csv) |
| change the board | `olga_board/design/board.py`, then `make.py` and `check.py` beside it. KiCad files are in `olga_board/kicad` |
| see it in 3D | [olga_board/3d](olga_board/3d/README.md) |
| run a NEMA 17 stepper motor instead | [stepper_board](stepper_board/README.md), the board of the first design |

```mermaid
flowchart LR
  R["Robot tool plug<br/>24 V and RS485"] --> B["OLGA board<br/>XIAO ESP32-S3"]
  B -- "24 V and CAN" --> M["Motor AK45-10<br/>driver inside"]
  U["USB, for set-up"] --- B
  M -. "pushes back when<br/>the power goes" .-> Q["Brake on the board"]
```

The two boards share the method, the holes of the 5 x 7 cm perfboard, the four screw holes and the robot plug. Only the OLGA board has the CAN port and the brake that the AK45-10 and the closing springs need.
