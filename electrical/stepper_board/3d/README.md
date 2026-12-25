# 3D model of the controller board

The finished board (rev A) with everything on it, for the mechanical assembly and the web page.
The places come from `../design/board.py`, the shapes from the makers' drawings and models.

**Designed, not built.** All numbers on this page are calculated from the model or come from datasheets.

![Board seen from the front right](img/front_right.jpg)

| Back left | Solder side |
|---|---|
| ![Board seen from the back left](img/back_left.jpg) | ![Solder side](img/below.jpg) |

## Files

| File | What it is |
|---|---|
| `controller_board.step` | the whole board in 42 parts named by reference: `PCB`, `U1`, `J1`, wires `W1` to `W8`, `Solder`. Every solid has a name and a color. 9.3 MB |
| `controller_board.glb` | the same for a web page, 1.3 MB. One node per reference with its name and value. Copper and print are pictures |
| `controller_board.json` | measured sizes: box around every part, USB, LED, button, cable headers with their plugs |
| `make_3d.py` | writes the three files, checks them and makes the pictures |
| `parts.py` | one function per package, with the middle and the largest size the maker allows |
| `cadio.py` | reads and writes STEP and GLB |

## Frame

Millimeters. The origin is the lower left corner of the board on the component side. x points right, y up, z out of the component side.
The solder side is at z = -1.6. The middle of the board is at x = 35, y = 25.

## Numbers for the box

| What | Where |
|---|---|
| Tallest part | F1, 17.6 mm. Then C1 with 16.1 (17.6 at most) and the USB socket with 15.5 |
| Solder side | the pins of U3 reach 2.5 mm below the board, SW1 1.9, J1 to J3 1.8, all others 1.6 or less |
| USB-C socket | front face at x = 68.66, so 1.34 mm inside the board edge. Middle of the opening at y = 33.90, z = 13.86. Opening 8.7 x 2.95, shell 8.9 x 3.2 |
| USB cable plug | body up to 12.5 x 6.6, it starts 0.45 to 1.85 mm in front of the socket: x from 69.1, y 27.65 to 40.15, z 10.56 to 17.16 |
| LED1 | tip at x = 70.06 (70.36 at most), axis at y = 7.22, z = 1.65, lens 2.9 mm wide |
| Button SW1 | middle at x = 52.78, y = 21.19, top at z = 4.3 |
| J1 with plug | x 5.98 to 11.73, y 23.88 to 36.28, z up to 9.8 |
| J2 with plug | x 21.18 to 33.58, y 2.55 to 8.30, z up to 9.8 |
| J3 with plug | x 36.42 to 48.82, y 2.55 to 8.30, z up to 9.8 |

The plugs of J1 to J3 go in from above and their wires leave upwards. Leave room for the bend.

The datasheet of the XIAO lets its USB socket stand out 1.80 +/-0.10 mm, Seeed's 3D model shows 1.53. With 1.80 the front face is at x = 68.93.

## Run it again

After every change of the board:

```
pip install build123d numpy scipy shapely pillow manifold3d vtk gerbonara
python make_3d.py           # writes STEP, GLB and JSON, about a minute
python make_3d.py check     # about a minute
python make_3d.py views     # the three pictures
```

* `--board my_board` takes another data file from `../design`.
* A package without a shape is drawn as a pink block, and the script says so. Add a function for it in `parts.py`.

Two makers' models are needed and are not in this repository. Download them and put them into `_media_in/cad`, or into another folder and add `--cad FOLDER`:

| Model | Put the file here |
|---|---|
| [Seeed XIAO ESP32-S3](https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32S3/res/seeed-studio-xiao-esp32s3-3d_model.zip) (zip) | `seeed_xiao_esp32s3/x/XIAO-ESP32S3 v2.step` |
| [Pololu DRV8825 driver](https://www.pololu.com/file/0J1226/drv8825-stepper-motor-driver-carrier-high-current.step) | `pololu_drv8825/drv8825.step` |

**Do not pass on** `controller_board.step` and `controller_board.glb`: they contain the shapes of these two models, and the makers state no license for them. Git ignores both files, `make_3d.py` makes them on your computer.

The GLB needs a viewer that knows `KHR_mesh_quantization`. The three.js loader of the project page does.

## What the check looks at

* Every solid is closed. No two solids overlap when all parts have the middle size of their datasheet.
* Small gaps, and which parts touch when every part has its largest size.
* The pins and holes of both modules sit over their pads.
* The plugs of J1 to J3 and a USB cable plug fit with nothing in the way.
* The written files are read back and compared with the model.

All passed on 2026-12-25. The holes of the XIAO model are within 0.001 mm of the pads, the pins of the driver model within 0.02 mm.

## Good to know when you solder

* R1 is 0.13 mm too close to the end of the driver socket. Push it a little to the right in its holes. The model shows it pushed by 0.18 mm.
* C3 at its largest size touches the socket of U4. Lean it 0.1 mm away.
* More tight pairs, 0.12 to 0.3 mm apart, for example R10 and JP3, R5 and JP4, R12 and U4, R8 and JP1, R8 and JP2, R10 and R11 at the driver socket, C1 and the driver socket.
* JP1 and JP4 touch each other. That is normal for pin strips side by side.
* The pins of U3 reach 2.5 mm below the board. You can cut them to 1.5 mm.

## Drawings used

| Parts | Source |
|---|---|
| U1, U2 sockets | [Sullins 10492](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/2601/P%28N%29PxCxxxLFBN-RC%2010492-E.pdf). 8.50 +/-0.25 tall |
| Pin strips JP1 to JP4 and under the XIAO | [Sullins 11635](https://datasheet.lcsc.com/datasheet/pdf/f1d37e89ba4c2f6c866df7ecc663ac8b.pdf?productCode=C7328435) |
| Shunts | [Sullins 11510](https://media.digikey.com/pdf/Data%20Sheets/Sullins%20PDFs/QPC02SXGN-RC.pdf) |
| J1, J2, J3 and their plugs | [JST XH](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf). The pins are 2.50 mm apart, the holes 2.54 |
| U3 | [Traco TSR 1](https://www.tracopower.com/tsr1-datasheet) |
| U4 socket | [TE 2199298](https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocNm=2199298&DocType=Customer+Drawing&DocLang=English&PartCntxt=1-2199298-2&DocFormat=pdf) |
| U4 chip | [TI package P](https://www.ti.com/lit/pdf/mpdi001), body thickness from JEDEC MS-001 |
| F1 | [Littelfuse RXEF110](https://www.littelfuse.com/assetdocs/ptc-rxef110-product-specification?assetguid=3f4939cf-a429-4a33-a0ef-94a2d0397966). Gives only the largest size, so F1 is drawn with it |
| D1, D2, D3 | [Vishay SB260](https://www.vishay.com/docs/88717/sb220.pdf), [Littelfuse P6KE](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/2582/P6KE%20Series.pdf), [Taiwan Semiconductor 1N5819](https://services.taiwansemi.com/storage/resources/datasheet/1N5817%20SERIES_H2104.pdf) |
| C1 | [Panasonic FR](https://industrial.panasonic.com/cdbs/www-data/pdf/RDF0000/ABA0000C1259.pdf) |
| C2, C3 | [Vishay K series](https://www.vishay.com/docs/45171/kseries.pdf). Largest size |
| Resistors | [Stackpole CF14](https://www.seielect.com/catalog/sei-cf_cfm.pdf) |
| SW1 | [Omron B3F](https://omronfs.omron.com/en_US/ecb/products/pdf/en-b3f.pdf) |
| LED1 | [Vishay TLLR4400](https://www.vishay.com/docs/83029/tllx440x.pdf) |
| Wires | [22 AWG hook-up wire](https://www.awcwire.com/product/07-22-1t), 1.47 mm over the insulation |
| USB cable plug | [Amphenol 191-PLC-932](https://www.farnell.com/cad/3933888.pdf), [GCT USB4970](https://www.mouser.lt/datasheet/3/1507/1/usb4970.pdf) for how far it goes in |

## What is simplified

* The board in the STEP is plain green. Copper and print are only in the GLB.
* Not drawn: the springs inside the sockets of U1 and U2, the solder on the two modules, a heat sink on the driver.
* Hand-cut legs end 1.5 mm below the board, solder cones are 1 mm high.
* The shunts are set for a DRV8825. JP2 is open.
* Colors are close, not exact.
