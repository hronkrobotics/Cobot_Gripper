# Workshop drawings

`drawing.py` makes everything a machine shop needs, straight from the table of a gripper. Designed, not built yet: all sizes are calculated until someone has measured a real part.

```
python drawing.py rail                     all machined parts
python drawing.py rail "Motor Plate"       only this part, machining.csv stays as it is
python drawing.py rail list                prints the holes it found, writes nothing
python drawing.py rail out=C:/some/folder  other output folder
python drawing.py rail inspect             inspection sheets of all printed parts that have a gdt entry
python drawing.py rail inspect "Finger"    only this printed part
python drawing.py rail features "Finger"   lists holes, slots and faces with their coordinates, to copy into gdt entries
python test_gdt.py                         checks the GD&T rules on a small block, about 10 seconds
```

Result in `mechanical/<gripper>/drawings/`:

| File | What it is |
|---|---|
| `base_plate.pdf` | drawing, A4 or A3 landscape, third angle |
| `base_plate.step` | the solid. Its zero point and axes are X0, Y0 and the front face of the drawing |
| `base_plate.dxf` | flat parts only: contours and holes, 1:1 in mm, one layer per depth |
| `machining.csv` | order list, opens in Excel |
| `warnings.txt` | read this before you order |

Inspection sheets go to the same folder: `inspect_<part>.pdf` for each printed part, and `inspect_warnings.txt`. The exact shape of a printed part is not copied there, the sheet names the file: `mechanical/<hand>/cad/step/<Part>.step` for the two hands, `print/3mf/<Part>.3mf` for options, bench tools and coupons. Export these files again after each change of the CAD. Printed parts that several tables use (fingers, pads, ring, flap, grommet, camera mount) have their GD&T in `common/gdt_shared_printed.py`. Without `out=` their sheets go to the folder named there as `area`: `common/drawings/`, `options/drawings/` or `rail/drawings/`.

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
    finish='Bead blasted, anodized black', material='Aluminum 7075-T6', rev='B', qty=2,
    front='-y',                                # which side of the part is FRONT, in the axes of the part
    section='y=30')}                           # where to cut, in drawing numbers. None = no section
FINISH = 'As machined, no coating'             # for all parts
```

The notes for robot plate, motor plate and hub are in `DRAW` at the top of `drawing.py`. When you write your own `notes`, they replace these.

## GD&T

Real GD&T per ASME Y14.5-2018: datums, feature control frames, exact (basic) sizes. The tool finds the features in the CAD by their coordinates, draws the symbols, and adds a last sheet HOW TO CHECK THIS PART. A part without a `gdt` entry looks as before.

| Part | What you get |
|---|---|
| Metal | the full drawing with frames. Exact positions stand in boxes. ISO 2768-1 m only where nothing else is given |
| Printed | an inspection sheet: some views, datums, frames, UP arrow and layer height, a table what to measure. The STEP file is the exact shape, a general profile tolerance covers the rest |

**Steps:** 1. `features` lists what the part has. 2. Copy the coordinates into the entry. 3. Draw the one part. 4. Read the warnings and look at the PDF.

### One example that works

From `link/table.py`, shortened. All coordinates are in the axes of the part script.

```python
DRAW['Outer Arm Right'] = dict(
    views=['+y', 'x=0', '-x'],                                  # printed parts only
    gdt=dict(
        datums=[
            dict(letter='A', on=('axis', (0, 0, 0), 8.15), what='Axis of the two pivot holes', how='One straight 8 mm rod through both holes'),
            dict(letter='B', on=('tab', (0, 0, 4.4), 58.8), size='58.8 +0.1/-0.3', what='Middle between the two collars', how='Caliper over both collars', m=2),
        ],
        frames=[
            dict(on=('axis', (0, 0, 0), 8.15), size='8.15 0/-0.13', char='position', zone=0.1, mod='M', m=1),
            dict(on=('axis', (0, 0, 78), 13.2), size='13.2 0/-0.18', char='position', zone=0.3, refs=['A'], lower=dict(zone=0.1), m=3),
            dict(on=('faces', [(0, 29.4, 4.4), (0, -29.4, 4.4)]), char='perpendicularity', zone=0.15, refs=['A'], m=2),
        ],
        basic=[dict(a=('hole', (0, 20, 0), 8.15), b=('hole', (0, 15.5, 78), 13.2), value=78)],
        general=dict(zone=0.6, refs=['A', 'B']),
        measure=[
            ('Pivot holes 8.15', '8 mm drill shank', 'The rod slides through both holes at once by hand', 'Turn an 8 mm drill through both, in one go'),
            ('Width over the two collars', 'Caliper', '58.5 to 58.9', 'Sand the longer collar on a flat plate'),
            ('Tip bearings to pivot holes', '8 mm and 5 mm rod, caliper over the rods', '84.35 to 84.65', 'Bond the bearings in a jig that sets 78.0'),
        ]))
DRAW['Outer Arm Left'] = dict(gdt=dict(mirror='Outer Arm Right'))   # mirror image: x changes its sign, views too
```

The metal example is `'Robot Plate'` in `common/olga_shared.py`.

### on: which feature

The point may be 0.06 off, not more. When nothing is there, the tool stops and lists what is near.

| on | Finds | The point |
|---|---|---|
| `('hole', (x, y, z), 6)` | one round hole | on the axis, between the two ends |
| `('holes', [(x, y, z), ...], 6.6)` | several equal holes, "4X" | the same for each |
| `('axis', (x, y, z), 8.15)` | all holes or shafts of this diameter on one axis, "2X" | anywhere on the axis |
| `('shaft', (x, y, z), 12)`, `('shafts', [...], 12)` | round outside | on the axis, between the two ends |
| `('slot', (x, y, z), 6.05)`, `('slots', [...], 6.05)` | two parallel walls that look at each other | in the middle, straight beside both walls |
| `('tab', (x, y, z), 58.8)`, `('tabs', [...], 58.8)` | two parallel outside faces | in the middle, straight beside both faces |
| `('face', (x, y, z))` | one face, flat or curved | on the face, not on an edge |
| `('faces', [(x, y, z), ...])` | several faces, "2X" | the same for each |
| `('plane', (x, y, z))` | all faces that lie in one plane | on one of them |
| `('group', [on, on, ...])` | mixed "on" entries of one kind and one size | |
| `'all'` | the whole part | |

The last number is the diameter or width in the CAD. You need it only when several sizes meet at the point. For a thread it is the tap drill size (3.3 for M4), the sheet writes "M4 x 0.7 - 6H" by itself.

### datums

`dict(letter='A', on=..., what='Back face', how='Lay it on a flat plate')`. Also: `size`, `n`, `m`, `view`, `note`, as in frames. Letters I, O and Q are not allowed. A hole, shaft, slot or tab as datum means its axis or middle plane.

Several faces that are one datum together: give them a frame with the same `on` and the note `'2 SURFACES'` (it stands instead of 2X), and write `with_frame=True` in the datum. The letter then hangs on that frame and not on one of the faces. With `view=` too, it is shown again on a face in that view.

### frames

| Field | Meaning |
|---|---|
| `on` | see above. Frames and datum letter on the same hole, shaft, slot or tab share one leader |
| `char` | `position`, `profile_surface` (or `profile`), `profile_line`, `flatness`, `straightness`, `circularity`, `cylindricity`, `perpendicularity`, `parallelism`, `angularity`, `circular_runout` (or `runout`), `total_runout` |
| `zone` | full width of the zone in mm. Ø is added by itself for axes. `dia=False` or `dia=True` changes that |
| `mod` | `'M'`, `'L'`, `'F'` free state, `'T'` tangent plane, `'P8'` projected 8 mm, `'U0.1'` unequal profile with 0.1 of the zone outside of the material. Several: `'M P3'` |
| `refs` | `['A', 'B(M)', 'C']`, at most three. `'A-B'` = common datum |
| `size` | `'6.6 +0.1/0'`: size of the CAD and its limits. It also goes into the hole table. `'[70.5]'` = basic size in a box, when a profile gives the limits. Not given: the limits from `tol=` or the docstring. `False` = no size text |
| `n` | how many features you expect, the tool stops when it finds another number |
| `lower` | second line of a composite frame: `dict(zone=0.1, refs=['A'])`, or a list of them |
| `also` | another frame under the first one: `dict(char='perpendicularity', zone=0.05, refs=['A'])`, or a list |
| `around` | `True` = all-around circle, only for a profile |
| `note` | one short line under the frame |
| `m` | number of the line in `measure`, first line = 1, drawn in a circle. A list is fine too |
| `view` | draw it in this view. Metal: `'front'`, `'back'`, `'right'`, `'left'`, `'top'`, `'bottom'`, `'section'`. Printed: as in `views` |

### The rest

- **basic**: `dict(a=on, b=on)` draws the exact distance in a box. `along='x'` measures along one axis only, `value=78` stops the tool when the CAD has another number, `outside=True` keeps the size out of the picture of the part. On metal parts the table of positions gets its boxes by itself, so you rarely need it.
- **general**: printed parts need it: `dict(zone=0.6, refs=['A', 'B', 'C'])`, a profile tolerance for all surfaces. Metal: leave it out.
- **measure**: `(what, with what, limit, what to do if it does not fit)`. Only tools a builder has: caliper, drill shanks or pin gauges, feeler gauge, square, flat glass, the bearing or pin itself. On a printed part every frame needs a line, else you get a warning.
- **zero**: metal only. X0 Y0 moves to the first datum hole you can see from the front. `zero='B'` takes another one, `zero=None` keeps the left lower corner. A slot or tab works too: `zero='C'` puts X0 (or Y0) on its middle plane, `zero='BC'` uses two of them.
- **views** (beside `gdt`, not inside): `'+y'` = seen from +y, `'x=0'` = cut at x = 0 seen from +x, `'x=0 from -x'`, `'-x up y'` = y points up, `('x=0', 'CUT THROUGH THE PINS')` = own title, `['+y', ['x=46.7', 'x=34.2']]` = two sheets, the inner list shares one. Not given: the tool picks views. Too many for one sheet at a readable scale: it makes more sheets.
- **layer** (beside `gdt`): layer height, 0.2 when not given.

### Choose values

1. Ask what the function allows. The calculations are in [../tolerances](../tolerances/PROCESS.md).
2. Compare with what the process holds, in the same file. A position zone is a diameter: a hole that may be 0.05 off in every direction needs Ø0.1.
3. Finer than the process? Do not write a wish. Ream or drill, choose from several parts, add a shim, bond it in a jig, take another datum, or change the size. Write that in the last column of `measure`.
4. Only what the function needs. Five to ten frames are enough for most parts.

M is good for a hole that a screw or pin must go through: a larger hole may then be further off. Do not use it for a press fit or a bearing seat.

## Order at JLCCNC

What their pages say (read on 2026-12-25, check again before you order):

- Upload the STEP and the PDF, **both with the same name**. DWG and DXF are fine too. ([ordering guide](https://jlccnc.com/help/article/cnc-machining-ordering-guidelines))
- Choose "Threads: yes" on the web page. If the web page and the drawing disagree, the web page wins. So set material, finish and tolerance there too.
- The STEP decides the shape. Threads, tolerances and roughness come from the drawing.
- No tolerance given means ISO 2768-m. Best possible is +/-0.02. H7 and h6 are not promised: ask, or bond, ream or polish that fit at home. ([capabilities](https://jlccnc.com/capabilities/cnc-machining-service))
- Thread at most 3 x the hole size deep. Inside radius at least depth / 10 + 0.5. ([design guide](https://jlccnc.com/help/article/cnc-machining-design-guideline))
- **Monthly offer, US$2 to 7 per part**: 6061, bead blasted and anodized, up to 200 x 200 x 15 mm, or 25 x 5 x 6 to 100 x 90 x 55 mm with holes in the edges. Their pages speak only of a STEP file, so do not count on the drawing being read: threads are found from the drill size, tolerance is ISO 2768-m. Model no edge break on a threaded hole, and no threads in parts thicker than 14 mm. Sharp inside corners get a radius of 0.5 (up to 5 mm thick) or 0.75. Steps on both faces are not possible, and very simple parts (a plate with a few holes) may be refused. ([offer](https://jlccnc.com/events/monthly-cnc-prototyping-subsidy), [rules](https://jlccnc.com/help/article/special-deal-design-guidelines))

The column "price class" in `machining.csv` compares size and tight sizes with this offer. It is a guide, not a quote.

## Before you order

1. `warnings.txt` has no line you cannot explain.
2. Open each PDF. Check hole kinds, depths and quantity against the CAD.
3. Quantity is per gripper. Order spares of cheap parts.

## Limits of the tool

- GD&T: it checks the grammar of the frames, not the sense of the values. Size limits of single flat distances (a thickness) are still notes.
- GD&T: a feature that no view shows straight from the side or from the front gives an error. Add a view, or a cut through it. Metal parts have fixed views: move `section=`.
- GD&T: about 12 frames fit on one metal sheet. With more it stops with "does not fit on A3".
- Tilted holes get a warning and no straight view.
- More than about 120 holes in one part: the names cover each other.
- Slopes, rounded edges and curves that are not arcs, for example gear teeth, are drawn but not sized. You get a warning, the STEP file has them.
