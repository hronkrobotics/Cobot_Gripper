# Workshop drawings

`drawing.py` makes everything a machine shop needs, straight from the table of a gripper. Designed, not built yet: all sizes are calculated until someone has measured a real part.

```
python drawing.py rail                     all machined parts
python drawing.py rail "Motor Plate"       only this part, machining.csv stays as it is
python drawing.py rail list                prints the holes it found, writes nothing
python drawing.py rail out=C:/some/folder  other output folder
```

Result in `mechanical/<gripper>/drawings/`:

| File | What it is |
|---|---|
| `base_plate.pdf` | drawing, A4 or A3 landscape, third angle |
| `base_plate.step` | the solid. Its zero point and axes are X0, Y0 and the front face of the drawing |
| `base_plate.dxf` | flat parts only: contours and holes, 1:1 in mm, one layer per depth |
| `machining.csv` | order list, opens in Excel |
| `warnings.txt` | read this before you order |

Ten parts take about 1 minute on a free computer, up to 10 when it is busy. Every run draws all parts new, so run it again after each change of the CAD. Close the PDFs and Excel first, Windows locks open files. When a part cannot be drawn, its old files are deleted, so you never order an old drawing.

## How to read a drawing

- **FRONT** is the side with more work on it, not always the front of the gripper. BACK is the same part turned over like a page.
- **X0 Y0** is the left lower corner, marked with a circle. Numbers without arrows are distances from there. On a round part X0 Y0 is the center (a flat at -4.5 lies 4.5 beside it), on an arm without straight edges it is the biggest hole.
- Every hole has a name. The table HOLES says what to do, the table POSITIONS says where. **P** points are corners of the contour before the radius, or centers of a radius (`ctr R3`).
- `40 x 13, 5.5 deep` in a pocket is its size along X, along Y, and its depth from the face you look at. `through` marks a window.
- The numbers below the side view are depths, measured from the front face.
- Thick line = visible edge, thin dashed line = hidden edge, thin gray line = soft change of shape. A 3/4 circle round a hole = thread.

## Threads

A STEP file has no threads, only the tap drill hole. The tool looks for the thread in this order:

1. `threads=` in `DRAW` (see below)
2. the name of the feature in the part script, for example `name='M3 threads, rear'`
3. a screw of the table that sits in the hole and has "thread" in its `FITS` line

A hole with the size of a tap drill and no thread note gives a warning that starts with THREAD, and the drawing says DO NOT ORDER YET in red.

| Thread | M2 | M2.5 | M3 | M4 | M5 | M6 | M8 | M10 |
|---|---|---|---|---|---|---|---|---|
| Tap drill, draw the hole with it | 1.6 | 2.05 | 2.5 | 3.3 | 4.2 | 5.0 | 6.8 | 8.5 |

Blind holes: full thread = depth of the drill hole minus half the drill size (JLCCNC asks for this), at most 3 x the thread. The tool also warns when a screw is longer than the full thread, or uses very little of it.

## Tolerances and notes

ISO 2768-m for everything. A tighter size must be asked for, best in the docstring of the part:

```python
"""6061, 5 mm. Tight: dowel holes 3.0 +0.02/+0.06, recess 31.5 +0.1, seat dia 12 h6"""
```

The tool puts each value on the hole, round shape, slot or pocket with that size and warns if there is none. Words such as "flat 0.05" or "+/-0.05 to the bore" cannot be matched to a size: you get a warning until you write them as a note.

Two tight dowel holes do not have a tight distance by themselves. With ISO 2768-m a distance of 30 to 120 mm may be wrong by 0.3 mm, and then the pins do not go in. The tool warns about it. Write a note with the word distance or position, for example `'Distance of holes H1 and H2: 42 +/-0.02.'`

More control, in `table.py` (all fields are optional, a wrong name gives an error):

```python
DRAW = {'Base Plate': dict(
    threads={2.5: 'M3', 4.2: ('M5', 14)},      # drill size: thread, or (thread, depth of full thread)
    plain=[5.0],                               # this size is not a tap drill
    tol={3.0: '+0.02/0', 6.05: '+0.05/0'},     # diameter, or width of a slot or pocket
    notes=['Front face flat within 0.05.'],
    finish='Bead blasted, anodised black', material='Aluminium 7075-T6', rev='B', qty=2,
    front='-y',                                # which side of the part is FRONT, in the axes of the part
    section='y=30')}                           # where to cut, in drawing numbers. None = no section
FINISH = 'As machined, no coating'             # for all parts
```

The notes for robot plate, motor plate and hub are in `DRAW` at the top of `drawing.py`. When you write your own `notes`, they replace these.

## Order at JLCCNC

What their pages say (read on 2026-12-25, check again before you order):

- Upload the STEP and the PDF, **both with the same name**. DWG and DXF are fine too. ([ordering guide](https://jlccnc.com/help/article/cnc-machining-ordering-guidelines))
- Choose "Threads: yes" on the web page. If the web page and the drawing disagree, the web page wins. So set material, finish and tolerance there too.
- The STEP decides the shape. Threads, tolerances and roughness come from the drawing.
- No tolerance given means ISO 2768-m. Best possible is +/-0.02. H7 and h6 are not promised: ask, or bond, ream or polish that fit at home. ([capabilities](https://jlccnc.com/capabilities/cnc-machining-service))
- Thread at most 3 x the hole size deep. Inside radius at least depth / 10 + 0.5. ([design guide](https://jlccnc.com/help/article/cnc-machining-design-guideline))
- **Monthly offer, US$2 to 7 per part**: 6061, bead blasted and anodised, up to 200 x 200 x 15 mm, or 25 x 5 x 6 to 100 x 90 x 55 mm with holes in the edges. Their pages speak only of a STEP file, so do not count on the drawing being read: threads are found from the drill size, tolerance is ISO 2768-m. Model no edge break on a threaded hole, and no threads in parts thicker than 14 mm. Sharp inside corners get a radius of 0.5 (up to 5 mm thick) or 0.75. Steps on both faces are not possible, and very simple parts (a plate with a few holes) may be refused. ([offer](https://jlccnc.com/events/monthly-cnc-prototyping-subsidy), [rules](https://jlccnc.com/help/article/special-deal-design-guidelines))

The column "price class" in `machining.csv` compares size and tight sizes with this offer. It is a guide, not a quote.

## Before you order

1. `warnings.txt` has no line you cannot explain.
2. Open each PDF. Check hole kinds, depths and quantity against the CAD.
3. Quantity is per gripper. Order spares of cheap parts.

## Limits of the tool

- It does not write flatness and position symbols. Use a note.
- Tilted holes get a warning and no straight view.
- More than about 120 holes in one part: the names cover each other.
- Slopes, rounded edges and curves that are not arcs, for example gear teeth, are drawn but not sized. You get a warning, the STEP file has them.
