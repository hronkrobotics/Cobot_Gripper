# How to order this board at JLCPCB

Designed, not built. The prices are in USD. They were read on 2026-12-25 without signing in, for the first gripper board, which has the same size and options.
They can change, and tax and duty are not shown.

## Steps

1. Open https://cart.jlcpcb.com/quote and add the file `olga_board_gerbers.zip` from this folder.
2. Check that the page reads **70 x 50 mm** and **2 layers**, and that the preview looks like `../docs/board_top.png`.
3. Set these options. Leave all the others as they are.

| Option | Pick | Why |
|---|---|---|
| Base material | FR-4 | |
| Layers | **2** | same price as 1 layer, and the holes are plated, so joints hold much better |
| Dimensions | 70 x 50 mm | |
| PCB quantity | 5 | the smallest order |
| Different design | 1 | |
| Delivery format | Single PCB | |
| PCB thickness | 1.6 mm | |
| PCB color | Green | cheapest and fastest |
| Silkscreen | White | |
| Surface finish | **HASL (with lead)** | the form may start on another finish, so set it by hand. Lead-free HASL costs about 1.20 more |
| Outer copper weight | 1 oz | |
| Via covering | Tented | there are no vias |
| Remove order number | leave the default | |
| PCB Assembly | **off** | all parts are soldered by hand. Assembly would have added about 46 USD on the stepper board |

## Cost for 5 boards

| Item | USD |
|---|---|
| 5 boards, 2 layers, 70 x 50 mm, leaded HASL | 2.00 (list price 4.00) |
| Shipping to Canada, Global Standard Direct Line, 8 to 12 business days | 1.50 (offer, list price 6.69) |
| **Total** | **about 3.50** before tax |

Express shipping was about 25 USD.

## The 8 wires

The board has one copper layer, so 8 short wires (W1 to W8) go on the component side, the same as on the perfboard. If you order the 2-layer board you can have these wires printed as copper for no extra money: set `PRINT_JUMPERS = True` in `../design/board.py`, run `python make.py` and `python check.py`, and upload the new zip. Then there are no wires to solder.

## Files

| File | What it is |
|---|---|
| `olga_board_gerbers.zip` | upload this: 7 Gerber files and 2 drill files |
| `gerbers/` | the same files, unpacked |
| `olga_board_bom.csv` | part list in JLCPCB format, only needed for assembly |
| `olga_board_positions.csv` | part positions in JLCPCB format, only needed for assembly |

The copper is on the bottom side only. The top side has pads and print. `python ../design/check.py` reads these files back and checks them.
