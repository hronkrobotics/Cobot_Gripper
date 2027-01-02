# Printing the grippers

Nothing has been printed yet. Times and grams come from the slicer, they are calculated until somebody has measured them. Limits come from data sheets and from judgement.

```
python cadkit/printing.py rail                 check, pictures, slicing and plates
python cadkit/printing.py rail check           only the check, no slicer needed
python cadkit/printing.py rail check "Box*"    only some parts, results go to print/some/
python cadkit/printing.py rail nozzle=0.6      PET-CF with the 0.6 nozzle: faster, holes and thin walls get worse
```
Run it in the folder `mechanical`, with the Python of the project (numpy, scipy, matplotlib, shapely, trimesh, manifold3d, build123d, vtk). A full run takes 2 to 10 minutes. Slices are kept, the next run is faster.

Results are written to `mechanical/<gripper>/print/`:

| File | What |
|---|---|
| `PLATES.md`, `plates.png` | which part on which printer, hours, grams, cost |
| `plates/*.3mf` | one project per plate, all settings inside, open it and print |
| `stl/`, `3mf/` | every part alone, already turned the right way up |
| `shots/*.png` | every part on the bed and from below. Red = problem, orange = thin wall, blue = bridge that should work. Pale red or orange = the place is hidden inside |
| `parts.csv` | all numbers |

The command ends with 1 when a part says FIX or is missing on the plates, else with 0. A part that could not be sliced is listed in `PLATES.md` under "Not on any plate".

## What the check looks at

| Word | Meaning | Limit |
|---|---|---|
| starts in the air | nothing at all below | never |
| flat ledge | flat ceiling held on one side only | 1.6 mm |
| thin edge begins in the air | for example the upper lip of a dovetail that is printed on its side. The slicer lays one line into the air and no support below it. Change the shape or add small ribs to break out, 10 mm apart | 5 mm long |
| hole starts in the air | the ring round a small hole above a wider pocket. Use `p.bridges()` | 1.6 mm LOOK, 2.5 mm FIX |
| bridge too long | flat ceiling held on two sides | 12 mm |
| slope | flatter than 45 degrees. Round holes across are fine up to about 8 mm | leans out 3 mm |
| wall, floor or roof | thinner than two good lines | PET-CF and ASA-GF 1.6 mm, TPU and PEBA 0.84 mm, floor 0.75 mm |
| small feet | first layer spots under 20 mm2 or 2 mm wide | gets a brim |
| warp | long, thin first layer. `some` and `high` get a brim, 5 mm if there is room. `high` also says LOOK | judgement |
| load | angle between main pull and layers, only when the table says `load=` | 30 degrees |

`ok` = print it. `LOOK` = will print, look at the remark. `FIX` = change the part, or live with supports (ledges, slopes and long bridges are sliced with supports then, look at the layers in the slicer first).
The tool sees shapes only. It does not know which face is a tight fit. Heights and lengths were tested on simple blocks with known sizes, not on printed parts.

## Print direction

First the table is asked, then the words in the part script, then the tool tries all six sides.

```python
'Front Shell': dict(make='parts_body.front_shell', kind='printed', mat='petcf', up='-z')      # -z of the drawn part points up on the printer
```
Words that are understood: `y = -13.5 on the bed`, `rear face (w = 45.2)`, `printed on its front face` (front = +Y).
Other optional fields: `load`, `nozzle`, `walls`, `fill`, `brim`, `support`. They are described at the top of `printing.py`.

## Printers and materials

| Material | Printer | Nozzle, bed | Fan | Dry before | Remarks |
|---|---|---|---|---|---|
| PET-CF | Adventurer 5M, hardened nozzle 0.4 (or 0.6) | 280, 85 | off, 30 % on bridges | 90 to 100 C, 12 h | 280 is the limit of the printer. Close the printer with the enclosure kit of its maker or a real enclosure, never with cloth, foam or cardboard. Stay near it, with a smoke alarm in the room. Do not bake parts with bearing or insert holes |
| ASA-GF | Adventurer 5M, hardened nozzle 0.4 | 270, 108 | 0 to 10 % | 80 C, 5 h | bends up at corners more than PET-CF, needs a real enclosure. Smells, use fresh air |
| TPU 95A | Bambu A1, 0.4 | 225, 45 | 50 to 100 % | 65 C, 6 h | from the outside spool, not through the AMS lite |
| PEBA 90A | Bambu A1, 0.4 | 240, 70 | 20 to 50 % | 70 to 75 C, 6 to 8 h | first try a small piece |

No fibre filament on the A1, its standard nozzle would wear out. Sources: the data sheets named in [PROCESS.md](../tolerances/PROCESS.md). TPU drying is our own value.

Two kinds of PET-CF print:
- **strong**: 5 walls and 100 % fill. This is what the allowed stresses in `README.md` stand for (16 / 8 MPa short, 10 / 5 MPa held).
- **light**: 4 walls and 40 % fill, for boxes and covers. Chosen when the script says for example "4 walls" or the table says `fill=0.4`.

Speeds are slow on purpose: 40 mm/s outside, 60 mm/s inside.

## Import the settings

The files in `../print_settings/` were made for Flash Studio 1.7 (Flashforge) and Bambu Studio 2.7.
In the slicer: File, Import, Import configs, then choose the files from `filament/` and `process/`. `@AD5M` is for the Adventurer 5M, `@A1` for the Bambu A1.
The easier way: open a plate from `print/plates/`, the settings are inside.
`printing.py` reads the same files. Change a value there and run it again. Do not rename them.

## Good to know
- Print the fit coupon first: `../print_coupon/README.md`.
- The tool starts the slicer without a window and with an empty settings folder. Your own slicer settings are not touched.
- Flash Studio can crash while it draws the small preview picture of a plate (seen with the version of 23 December 2026). So the tool only takes times and grams from it and writes the plate files itself. They have no preview picture, everything else is the same.
- `film=True` in the table of a hand closes a screw hole above a pocket with one thin layer, so that the ceiling of the pocket gets flat. Push the layer out after printing.
- Filament prices are in the filament files (CAD per kg, December 2026). The table shows US$ at 1.4339 CAD.
- On a computer without the A1 slicer, TPU and PEBA are planned for an Adventurer 5M too.
