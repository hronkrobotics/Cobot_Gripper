# Strength and stiffness of parts (finite elements)

Linear statics with 10-node tetrahedra. Input: a part of the CAD kit or a STEP file. Output: numbers, one JSON file, one picture page.
Everything that comes out is a calculation, not a test. Units: mm, N, MPa, g.

| File | What it does |
|---|---|
| `fea.py` | model, mesh (gmsh), solver (MKL Pardiso), results |
| `geometry.py` | gets the solid, with other parameters if wanted. Files in `mechanical/` are never changed |
| `select_faces.py` | faces chosen by plane, cylinder, screw ring, rectangle, box |
| `materials.py` | material data and allowed stresses, each with its source |
| `picture.py` | the picture page |
| `sweep.py` | table of numbers in, csv table and chart out |
| `examples.py` | a metal plate of OLGA Rail, a printed part of OLGA Link, a glued joint, a screwed joint, a sweep. Copy the nearest one |
| `olga/link.py`, `olga/rail.py`, `olga/iris.py` | every loaded part of the three hands in every load case, see [the three hands](#the-three-hands) |
| `validate.py` | check against formulas and published values |
| `requirements.txt` | the Python packages and the versions this was checked with |
| `results/` | everything the scripts write |

Needs Python 3.12 with the packages in `requirements.txt`. One time, in the folder `dev/simulation/fea`
(the environment is kept outside the repo):

```
py -3.12 -m venv "%USERPROFILE%\fea-env"
"%USERPROFILE%\fea-env\Scripts\python" -m pip install -r requirements.txt
```

`python` below means this `fea-env\Scripts\python`, or any other Python that has these packages. Start the commands in the folder `dev/simulation/fea`.
Without pypardiso it still runs, but much slower.

## Run a new part

```
python fea.py faces "rail/parts_drive.py:Jaw"
```

lists every flat and round face, written so that it can be pasted into a script. Take the screw positions, the head planes and the loaded face from this list.
Then write a script like this one and start it with `python my_part.py`. `r.save()` and `r.picture()` write to `results/`, `folder='my_results'` puts them somewhere else.

```python
import sys; sys.path.insert(0, 'dev/simulation/fea')                             # the way from the folder you start in
from fea import *
m = Model('Motor plate, 7 N m')
m.add('plate', 'rail/parts_drive.py:Motor Plate', '6061')                   # printed: 'petcf', layers='z', load='held'
for x, y in SCREWS:                                                         # places of the four M3 screws, from the list above
    m.fix(Ring('z', at=(x, y), on=70.5, r=(1.8, 3.0)), name='M3 head')
m.remote(Cyl('z', at=(0, 0), r=19.2), point=(0, 0, 70.5), M=(0, 0, 7000), name='motor torque')
r = m.run(); r.show(); r.save(); r.picture()
```

A part takes 15 to 100 s on the shared computer and about 1 GB of memory for 100,000 unknowns (standard: 2 to 3 GB). The part source is one of:
`'x.step'`, `'rail/parts_drive.py:Part Name'`, `'rail:Part Name'` (from `rail/table.py`), or a build123d shape.

**Other numbers without touching a file:** `params={'params.MP_T': 4}`. All numbers that are calculated from it follow.
A number that is written inside a function: `patch=[('parts_drive', 'old text', 'new text')]`, the old text must occur exactly once.

**Big plates with many threads:** `m.add(..., holes=3.4)` fills round holes up to 3.4 mm, `keep=[(x, y, z)]` leaves some open. Only for holes that are far from the stressed place.

### Faces

`Plane(z=5, side=1)`, `Plane(normal=(0, 1, 1), at=(x, y, z))`, `Cyl('y', at=(x, z), r=2.6, span=(0, 8))`, `Ring('y', at=(x, z), on=-32.5, r=(1.7, 2.75))`,
`Rect('y', on=0, x=(0, 20), z=(5, 30))`, `Box(x=(0, None))`, `All()`. Combine with `&` (both), `|` (either), `-` (without), `.of('body')`.
`at` holds the two coordinates that are not the axis, in the order x, y, z.
`Ring` and `Rect` are cut into the surface, so their edge lies where you put it (area of a narrow ring within about 4 %). Keep their edge exactly on another edge or at least 0.2 mm away from it, a very narrow strip can stop the mesher. `Box` takes whole elements: its edge is jagged and moves with the mesh.

### Printed parts and moved parts

`layers='z'` is the print direction in the axes of the part script: the layers lie across it. `layers=(1, 0, 1)` works too.
`add(..., frame=(origin, x, y, z))` moves a part to its place, the layer direction turns with it. Selectors, loads and probes are always in the axes of the model, after the move.

### Supports

| Call | Use |
|---|---|
| `fix(sel)` | clamped, for screw heads use a `Ring`. `free='x'` lets it move along x (rail block) |
| `slide(sel)`, `symmetry(sel)` | moves only in its plane |
| `cylinder(Cyl, radial, axial, turning)` | pin or bearing: choose what is stopped |
| `spring(sel, (kx, ky, kz))` | elastic support, N/mm for the whole area |
| `prescribe(sel, fn)` | given movement, `nan` = free. It counts once in every load case, also in a combined one |

### Loads

`force` (evenly spread), `remote` (force and moment at a point away from the part, adds no stiffness), `bearing` (pin in a hole, cosine pressure on one half),
`pressure`, `traction`, `weight`, `accelerate`. Each takes `case='name'`. `combine('both', case_a=1, case_b=2)` adds cases, `combine('both', **{'torque 7 Nm': 1, 'shock 10 g': 1})` if the names have spaces.
Moments in N mm, `accelerate` in m/s2, `weight` in g. `pressure` pushes on the surface when it is positive.

### Several bodies

- Bodies that touch are **glued** (shared nodes). A gap of 0.002 mm or more separates them. The result lists the touching area of every pair and warns when a body touches nothing.
- `screws('A', 'B', [Ring(...), ...])`: joined only in the rings. Outer radius: radius of the head, at most plus half the plate thickness (pressure cone).
- `loose('A', 'B')`: they touch but are not joined.
- `tie(face_a, face_b, gap=0.12)`: bonded over a small gap, for a tenon in its slot or a bearing in its seat. The result says how much of `face_a` was bonded.
  A sideways force that crosses the gap loses the moment force x gap. The balance shows it as rest moment, normally far below 1 % of the other moments.
- If two bodies overlap, the shared volume goes to the first one and a warning says how much.

### Sweeps

```python
from sweep import sweep, grid
sweep('bracket_thickness', one, grid(T=(3, 4, 5, 6), R=(1.5, 4)), chart=dict(x='T', lines='R', y=['stress_MPa', 'stiffness_push', 'mass_g'], limit={'stress_MPa': 130}))
```

`one(T, R)` builds the model and returns `m.run(quiet=True)`. Finished rows are kept in the csv file. No new row starts late in a run, so start the same command again
until it says "complete". **After the CAD part has changed use `again=True` once or delete the csv file**, the sweep cannot see that by itself.
`max_dof=110000` makes a row faster. Look at the columns `check_by_hand` and `mesh_ok` before you believe a row.

## Read the result

1. **Margin** = allowed stress / found stress. Found stress is the largest value that is *not* next to a support or a sharp inside corner.
   A margin alone is therefore not a pass. Read point 2 as well.
2. **Next to supports / sharp corners**: listed separately. In a corner without a radius the stress has no true value, it grows with every finer mesh.
   If such a value is above 75 % of the allowed stress the page says "Check by hand". Then: draw the real radius, or replace the clamp by something softer, or judge it by nominal stress.
   "Next to" means closer than `near`, which is the element size (about 0.6 x wall thickness) if you give none. Use the same `near` for parts you compare.
3. **Mesh**: a second, finer mesh is always calculated, and a third one around the hot spot if the stress still changed by more than 5 %.
   "Mesh not fine enough" or "NOT SURE" means the stress may still rise, also when the margin is above 1. Do not use such a margin. Use `refine=[(Cyl(...), 0.5)]` or `refine=[((x, y, z), radius, size)]`. `smallest` is the lower limit for every element, so it must not be larger than the size in `refine`.
   If the largest value lies at the rim of a support zone, up to 15 % change is accepted and a note says so.
   A warning about "flat elements" means two edges almost lie on each other (a `Ring` that misses its hole by a hair). Correct the numbers, the stress there can be far too high.
4. **Balance**: the support forces must equal the loads. The page shows the rest, normally below 1e-6 N. The JSON file has the force and moment of every single support, good for a check by hand.
   Where two supports meet at an edge, each gets the force in the directions that it holds. Between two clamps that touch each other the split is arbitrary, only the sum counts.
5. **Stiffness** = force / movement of the load point in the direction of the load. The part itself, with supports that do not give. Screws, bearings, rails and glue are not in it.
   With several loads in one case only the movement is given, because force / movement would be no stiffness then.

### How the stress is judged

- Metal: von Mises against the allowed stress (6061: 130 MPa, yield 276).
- Printed parts with `layers=` have less stiffness and strength across the layers. Two checks, the worse one counts:
  - across layers: sqrt(pull^2 + 3 x shear^2) between layers, against 8 MPa short, 5 held, 2.5 warm (PET-CF);
  - along layers: von Mises of the stress in the layer plane, and pressure across the layers, against 16 / 10 / 5 MPa.
- `load='held'` also halves the stiffness of printed parts (creep, as in [assumptions](../../../docs/studies/assumptions.md)).
- The table is in `materials.py`. The values for steel, stainless, brass, POM, TPU, PEBA and most of ASA-GF are own choices, the text next to each says so.

## The three hands

`olga/link.py`, `olga/rail.py` and `olga/iris.py` calculate the whole hands on the final CAD. They use the mesh, the solver, the materials and the limits from above. The big models are solved once for many unit forces, 1 N at every place where something pushes. A load case is then a sum of these results, so a new load case takes seconds.

```
python olga/iris.py list                 names of the load cases
python olga/iris.py                      every load case
python olga/iris.py side_50N             one load case again
python olga/iris.py report               table, numbers, text and pictures again
```

| Hand | Results | Stress counts from |
|---|---|---|
| OLGA Link | [link.md](olga/results/link.md), all rows in [link.csv](olga/results/link.csv) | 2 mm beside a sharp edge |
| OLGA Rail | [rail.md](olga/results/rail.md), all rows in [rail.csv](olga/results/rail.csv) | 1 mm beside a sharp edge |
| OLGA Iris | [iris.md](olga/results/iris.md), all rows in [iris.csv](olga/results/iris.csv) | 1 mm beside a sharp edge |

Link and Rail count most screwed joints as glued. The arms of Iris are held by one big screw each, and its crown by three. So `iris.py` has real joints there: the faces push on each other but never pull, they can open, and the tight screws are in the calculation. It finds the forces with the least squares method for numbers that cannot be negative. The epoxy round the steel core of a finger fills the air in its socket. In the model it can be pressed, but it does not pull. Each joint of an arm is divided into pieces, with one force on each piece. Cut the borders of such pieces into the CAD first (`scored()` in `iris.py`), so that every mesh has the same pieces. Without that the forces were different in every mesh, by up to 50 %. The pieces must also be small where a hard part ends or has a corner. One force on a whole flat hid the highest pressure in the finger socket of Iris: 124 % of the limit became 159 % with strips of 0.15 to 1.4 mm at the corners of the steel core. A model of the head of the arm alone does this in three minutes.

The unit results stay in a cache folder outside the repo (variable `OLGA_FEA_CACHE`, else the temp folder). They are made new when the CAD changes. On a laptop with 24 cores the first run of `link.py` took half an hour. `rail.py` took about one hour and `iris.py` one and a half hours, but they shared the laptop with other work. The next run needs 2 to 4 minutes. The largest models take 3.6 GB of memory in `rail.py`, 4.1 GB in `iris.py` and 4.5 GB in `link.py`.

The published results of OLGA Link are from December 2026. On 2 January 2027 we ran `link.py` again from the start, with finer steps on the curves of the body. Of the 67 results with a margin below 1.3, 57 came out the same, and the worst one moved by 4.2 %. Right beside a sharp edge the changes are larger. There the first spot of the back shell bends for good at 140 N from the side, and in the published run at 125 N. The rules for using the hand are the same with both runs, so we kept the published one.

## Compare with Fusion

1. `m.save_step()` writes the same solid that was calculated here (small chamfers, engraved text and bridge steps left out).
2. Split the faces for the screw rings in Fusion with the same radii. Fix those faces.
3. Same load on the same face. `remote` here = "Remote Force" in Fusion, set to the version that does not stiffen the face if there is a choice.
4. Set the same E and nu: Fusion's own 6061 differs a little from ours (69000 MPa, 0.33). Printed parts: set `layers=None` here, Fusion statics has one E for all directions.
5. Compare movement first (within 2 to 3 %), then stress at the same `probe` points at least one wall thickness away from supports and corners.
   Never compare the two maximum values: Fusion's maximum includes the corners and supports.

## Limits of the method

- **Linear**: small movement, no plastic flow, no cracks, no buckling, no fatigue, no impact. TPU and PEBA parts bend far: use this only for a first idea.
- **No contact.** Loose faces can pass through each other, a warning gives the depth. This is wrong or doubtful for:
  - screwed plates that press on each other beside the screws: the real joint is stiffer, stress near the screws is different;
  - screw joints that gap open or slip, and all of the preload: not calculated;
  - pins with play, bearing seats, rail blocks, a finger key in its slot: the load spreads differently than assumed;
  - `cylinder` supports: they also pull on the back of the hole, a real pin only pushes. Use `bearing` on the loaded hole if the stress at the hole matters.
- The cosine pressure of `bearing` is an assumption for a close fitting pin. With play the pressure is more concentrated.
- Clamped rings are infinitely stiff, so stiffness comes out a bit high and stress at the ring too high.
- `tie` joins with rigid glue. It says nothing about the strength of the bond.
- Printed parts are calculated solid. With less than full infill they are softer and weaker. Layer data are assumptions until test bars are pulled.
- Threads, small chamfers (up to 1 mm), text and bridge steps are left out (`simplify=False` keeps what the CAD part has).
- Large thin shells with ribs need 400,000 to 700,000 unknowns. The tool refuses a mesh above 250,000 unknowns. Fill holes, cut out the interesting piece, or raise `max_dof` and expect minutes and several GB.

## Check of the solver

`python validate.py` (all, 2 to 3 minutes) or `python validate.py beam hole pin`. 70 rows. Largest difference to a formula or published value: 1.45 %.
The groups shaft, bars, turned, traps and cad were added later, written separately from the solver. "traps" repeats cases that an older version got wrong.

| Case | Ours | Reference | Difference | Source |
|---|---|---|---|---|
| beam: tip movement | 1.141 mm | 1.1521 mm | -0.96 % | 1 |
| beam: root stress, line through the stress at x = 30 and 60 | 5.998 MPa | 6 MPa | -0.03 % | 1 |
| hole: stress factor at a hole in a thick plate, middle | 3.2193 | 3.2214 | -0.06 % | 2 |
| hole: stress factor at a hole in a thick plate, quarter | 3.1849 | 3.184 | +0.03 % | 2 |
| hole: stress factor at a hole in a thick plate, surface | 2.7821 | 2.7942 | -0.43 % | 2 |
| hole: thin strip, d/W = 0.2, factor on the full section | 3.157 | 3.14 | +0.54 % | 3 |
| pin: cosine load on a hole, factor on the bearing stress, middle | 1.7369 | 1.7526 | -0.89 % | 4 |
| pin: cosine load on a hole, factor on the bearing stress, surface | 1.4173 | 1.4381 | -1.45 % | 4 |
| pin: pin on one side, bearing() against the pressure formula | 25.27 MPa | 25.27 MPa | +0.00 % | 5 |
| ring: pulled ring, hoop stress beside the load line, inside | 128.3 MPa | 127.45 MPa | +0.67 % | 6 |
| ring: pulled ring, hoop stress beside the load line, outside | -93.31 MPa | -92.74 MPa | +0.61 % | 7 |
| ring: quarter hook with an end force, hoop stress at 60 degrees, inside | 159.74 MPa | 159.76 MPa | -0.01 % | 8 |
| ring: quarter hook with an end force, hoop stress at 60 degrees, outside | -106.48 MPa | -106.5 MPa | -0.02 % | 8 |
| plate: clamped round plate, movement of the middle | 0.2414 mm | 0.2437 mm | -0.94 % | 9 |
| plate: clamped round plate, stress in the middle | 77.84 MPa | 77.93 MPa | -0.12 % | 9 |
| patch: patch test, isotropic: largest error in stress | 9.3e-15 share | 0 share | +0.00 % | 10 |
| patch: patch test, printed, layers tilted: largest error in stress | 1.8e-14 share | 0 share | +0.00 % | 10 |
| patch: patch test, printed, with a round hole (curved elements): largest error in stress | 6.5e-06 share | 0 share | +0.00 % | 10 |
| layers: stiffness pulled at 0 degrees to the layers | 3500.1 MPa | 3500 MPa | +0.00 % | 11 |
| layers: stiffness pulled at 45 degrees to the layers | 1957.6 MPa | 1958 MPa | -0.02 % | 11 |
| layers: share of the strength across layers, 45 degrees | 0.5 | 0.5 | -0.00 % | 12 |
| layers: stiffness pulled at 90 degrees to the layers | 2000 MPa | 2000 MPa | -0.00 % | 11 |
| layers: share of the strength across layers, 90 degrees | 0.5 | 0.5 | +0.00 % | 12 |
| extras: force 30 mm beyond the end (remote), movement of the end | 0.3815 mm | 0.38392 mm | -0.63 % | 13 |
| extras: moment on the end (remote), turn of the end | 0.196 deg | 0.19644 deg | -0.23 % | 13 |
| extras: own weight x 100, movement of the end | 0.0234 mm | 0.023626 mm | -0.96 % | 13 |
| extras: two pieces bonded over a 0.05 mm gap (tie), force on the end | 0.2446 mm | 0.24678 mm | -0.88 % | 1 |
| extras: the same, force that arrives in the support | 50 N | 50 N | +0.00 % | 14 |
| extras: two bars that only touch (loose), force on both | 0.9719 mm | 0.97821 mm | -0.65 % | 15 |
| extras: acceleration of 100 g against own weight x 100 | 0.09265 mm | 0.09265 mm | +0.00 % | 16 |
| extras: combined case 2 a - b | 1.853 mm | 1.8534 mm | -0.02 % | 17 |
| extras: screw ring between two bars, area that is joined | 16.49 mm2 | 16.493 mm2 | -0.02 % | 18 |
| extras: stiff block on a spring support, 500 N/mm | 0.2 mm | 0.2 mm | +0.00 % | 19 |
| extras: thick cylinder, hoop stress in the bore | 16.67 MPa | 16.667 MPa | +0.02 % | 20 |
| extras: thick cylinder, outside gets bigger by | 0.001905 mm | 0.0019048 mm | +0.01 % | 20 |
| shaft: round bar in torsion, turn of the end | 0.4182 deg | 0.41815 deg | +0.01 % | 21 |
| shaft: round bar in torsion, shear at the skin (with its sign) | 14.86 MPa | 14.737 MPa | +0.84 % | 21 |
| shaft: round bar in torsion, shear half way in | 7.352 MPa | 7.3683 MPa | -0.22 % | 21 |
| shaft: round bar in torsion, moment in the wall | -5000 N mm | -5000 N mm | -0.00 % | 14 |
| shaft: moment on a tube (remote), stress on the +x side (pressed) | -10.79 MPa | -10.783 MPa | +0.07 % | 22 |
| shaft: moment on a tube (remote), stress on the -x side (pulled) | 10.77 MPa | 10.783 MPa | -0.12 % | 22 |
| shaft: moment on a tube (remote), sideways movement of the end | 0.03835 mm | 0.03851 mm | -0.42 % | 22 |
| shaft: disc held on its rim by cylinder(), turn of the bore | 0.00127 deg | 0.0012701 deg | -0.01 % | 23 |
| shaft: the same, moment in the rim | -5000 N mm | -5000 N mm | -0.00 % | 14 |
| bars: hanging bar, own weight, movement of the end | -0.022 mm | -0.022002 mm | -0.01 % | 24 |
| bars: hanging bar, own weight, stress at 3/4 of its length | 11.55 MPa | 11.551 MPa | -0.01 % | 25 |
| bars: hanging bar, force in the ceiling | 1540.2 N | 1540.2 N | +0.00 % | 14 |
| bars: wide plate on two edges, movement of the middle | -1.558 mm | -1.5611 mm | -0.20 % | 26 |
| bars: wide plate on two edges, stress along it | 234.2 MPa | 234.38 MPa | -0.07 % | 26 |
| bars: wide plate on two edges, stress across it | 77.29 MPa | 77.344 MPa | -0.07 % | 26 |
| bars: the same, force in one edge (its corners also belong to the sides) | 375 N | 375 N | +0.00 % | 14 |
| bars: the same, the sides must not carry any load: force + 1 | 1 N | 1 N | +0.00 % | 27 |
| bars: two metals glued, bent: steel, free side | -126.1 MPa | -126.11 MPa | -0.01 % | 28 |
| bars: two metals glued, bent: steel, at the joint | 1.116 MPa | 1.116 MPa | -0.00 % | 28 |
| bars: two metals glued, bent: aluminum, at the joint | 0.3906 MPa | 0.39061 MPa | -0.00 % | 28 |
| bars: two metals glued, bent: aluminum, free side | 74.61 MPa | 74.606 MPa | +0.01 % | 28 |
| bars: two metals glued, bent: turn of the end | 1.458 deg | 1.4579 deg | +0.01 % | 28 |
| turned: printed bar placed with frame=, movement of the end | 2.004 mm | 2.004 mm | +0.00 % | 29 |
| turned: printed bar placed with frame=, stress along it | 4.9379 MPa | 4.9382 MPa | -0.01 % | 29 |
| turned: printed bar not turned, stress along it | 4.9382 MPa | 5 MPa | -1.24 % | 30 |
| traps: round seat bonded over a gap, coarse mesh: bonded area | 552.9 mm2 | 552.92 mm2 | -0.00 % | 31 |
| traps: support that touches a bond: its force | 100 N | 100 N | +0.00 % | 14 |
| traps: support that touches a bond: false side force + 1 | 1 N | 1 N | +0.00 % | 14 |
| traps: narrow ring on a coarse mesh: its area | 49.764 mm2 | 49.763 mm2 | +0.00 % | 18 |
| traps: 0.5 mm inside radius, standard size: found stress | 247.9 MPa | 247.6 MPa | +0.12 % | 32 |
| traps: 0.5 mm inside radius, start size much too big: found stress | 248.8 MPa | 247.6 MPa | +0.48 % | 32 |
| cad: Motor Plate, volume of the mesh | 6709.2 mm3 | 6709.1 mm3 | +0.00 % | 33 |
| cad: Motor Plate, volume with small chamfers and text left out | 6709.1 mm3 | 6709.1 mm3 | +0.00 % | 34 |
| cad: Motor Plate, length of the box diagonal | 92.407 mm | 92.407 mm | +0.00 % | 34 |
| cad: Motor Plate, worst of 55 faces chosen with the text from "fea.py faces": area | 0.99682 | 1 | -0.32 % | 33 |

Sources:

1. Euler-Bernoulli beam plus Timoshenko shear, factor 5/6 (any strength of materials book)
2. NASA TP-3192 (Shivakumar and Newman 1992), equations 5 to 7 with Tables 3 and 4: 3D finite elements, fit within 1 %. ntrs.nasa.gov/citations/19920016754. Ends pulled straight, because only this gives its thin plate value
3. Heywood fit 2 + (1 - d/W)^3 on the net section, within 2 % of Howland (Peterson handbook chart), thin plate
4. NASA TP-3192 (Shivakumar and Newman 1992), equations 5 to 7 with Tables 3 and 4: 3D finite elements, fit within 1 %. ntrs.nasa.gov/citations/19920016754. Ends straight and free of force
5. the same load written as a formula, same mesh
6. Winkler-Bach curved beam theory (Timoshenko, Strength of Materials; same case as Roark, circular rings, case 1). The formula is a beam theory: +2.3 % at half radii 20 / 30, +0.7 % here, +0.2 % at 24 / 26
7. Winkler-Bach curved beam theory (Timoshenko, Strength of Materials; same case as Roark, circular rings, case 1)
8. exact plane solution for a curved bar with an end force (Golovin; Timoshenko and Goodier, Theory of Elasticity, bending of a curved bar by a force at the end)
9. Kirchhoff plate, clamped edge, plus Mindlin shear term (Timoshenko, Theory of Plates and Shells)
10. exact: any linear field must come out without error (curved elements: a very small error from the four point rule is normal)
11. off-axis stiffness of a transversely isotropic bar (Lekhnitskii; Jones, Mechanics of Composite Materials)
12. the rule in README, by hand
13. two bodies glued in the middle, Euler-Bernoulli beam plus Timoshenko shear, factor 5/6 (any strength of materials book)
14. balance
15. Euler-Bernoulli beam plus Timoshenko shear, factor 5/6 (any strength of materials book), two bars of half the height
16. must be the same number
17. sum by hand, both cases bend the bar the same way
18. area of the ring
19. force / spring rate
20. Lame thick cylinder, plane stress (exact)
21. Saint-Venant torsion of a round bar (exact)
22. bending stress M z / I and movement M L^2 / 2 E I (any strength of materials book)
23. exact plane solution, shear T / (2 pi r^2 t)
24. exact: rho g L^2 / 2 E
25. exact: weight below / area
26. plate bent to a cylinder (Timoshenko, Theory of Plates and Shells), plus shear, factor 5/6
27. a sliding face pushes only square to itself
28. bending of a beam from two materials, transformed section (any strength of materials book)
29. same part not turned. Layers must turn with the part
30. force x lever / (b h^2 / 6). The stress does not depend on E
31. area of the seat
32. own calculation of one half with 0.07 mm elements in the radius, same solver: checks the automatic mesh, not the theory
33. exact OpenCascade solid
34. exact OpenCascade solid as drawn

Notes:
- The tip of the beam moves 1 % less than the formula because a full clamp also stops the sideways strain at the root. The formula does not know this.
- NASA TP-3192 has two misprints as printed: the variable must be 2 z/t, and the coefficient -1.1525 in Table 3 must be -1.5125, as in the program listing of the same report. Only then the equations follow its own figures.
- The patch test with a round hole is not exact because curved elements are integrated with four points. The error is 0.0007 %.
- The reference checks prove the solver. They do not prove that loads, supports and material data of a part are right.
