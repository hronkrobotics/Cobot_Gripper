# CAD kit

Python scripts that draw every own part of the grippers. The same script builds
- a native Fusion part with sketches and features (`fx.py`, run inside Fusion), and
- the same solid without Fusion (`fx_local.py`, OpenCascade), so anybody can build, check and draw the grippers on any computer.

| File | Job |
|---|---|
| `shapes2d.py` | outlines: `rect rounded circle slot hexagon octagon hull move` |
| `fx.py` / `fx_local.py` | class `Part` with the features below, for Fusion / without Fusion |
| `cadkit_local.py` | import it first and `from fx import *` gives the version without Fusion |
| `frames.py` | positions and directions `(origin, x, y, z)`: `at frame mul rot_x rot_y rot_z FLIP` |
| `asm.py` | one table per gripper: overlap check, mass, pictures, STEP, GLB, part count |
| `asm_fusion.py` | the same table becomes a Fusion assembly with joints |
| `joints.py` | finds the joints of a gripper from the places of its groups: `python joints.py link` lists them |
| `springs.py` | cuts the springs into short pieces, so that they get shorter in Fusion when you drag a finger: `python springs.py link` |
| `export_fusion.py` | writes STEP and STL of every part and STEP and f3d of the whole gripper, run inside Fusion |
| `clean_f3d.py` | takes your Windows user name out of an exported f3d file, run it before you pass the file on |
| `export_robot.py` | MuJoCo and URDF models, see `dev/simulation/robots/README.md` |
| `printing.py` | print direction, thin places, overhangs, 3MF files, see [PRINTING.md](PRINTING.md) |
| `drawing.py`, `gdt.py` | workshop drawings of the metal parts and inspection sheets of the printed parts, with GD&T, see [DRAWINGS.md](DRAWINGS.md). `test_gdt.py` tests the GD&T rules |
| `photo.py` | photo-like pictures with Blender |

## A part script

```python
from fx import *

def spine_plate():
    p = Part('Spine Plate')                                   # name = name in the table
    p.ext('xz', rect(-80, 10, 80, 70, 4), -22, -14, NEW, holes=[circle(0, 45, 19)], name='Plate')
    p.cut('xz', [circle(x, 28.5, 1.25) for x in (-60, -40, 40, 60)], -23, -13, name='M3 threads, rail')
    p.chamfer(p.rim('y', -14), 0.4, 'Front edge')
    return p.done()
```
- millimeters. Draw a part where it sits in the CLOSED gripper (world frame) or around its own origin, and say which in the module header.
- planes: `'xy'` normal +Z, `'xz'` normal **+Y**, `'yz'` normal +X, `('tilt', deg)` = xy turned about X. An outline point `(u, v)` is given in the two plane letters in that order. `ext(plane, outline, from, to, op, holes)`: from and to are positions along the normal.
- outlines: `rounded([(u, v), (u, v, r), ...])` polygon with a radius per corner; `rect(u0, v0, u1, v1, r)`; `hull([(u, v, r), ...])` tight belt round circles, good for links; lists of outlines are allowed (they must not overlap each other).
- features: `ext`, `cut`, `turn` / `rcut` (half outline `[(radius, height), ...]` turned about Z or Y, curves allowed), `spin` (the same about any axis), `hole`, `rod`, `word`, `text`, `bridges`, `tool` + `combine`, `mirror`, `fillet`, `chamfer`, `done`. Pick edges with `p.rim('z', height)` (outer edge of the biggest flat face there, `inner=True` for its holes) or `p.edges(lambda e, b: ...)` where `b = [x0, y0, z0, x1, y1, z1]` is the box of the edge. Use only the box, then the same line works in Fusion.
- `p.hole((x, y, z), '-y', 3.4, 8, head=6.6, name='M3 countersunk')` drills from a point on a face in any direction (`'+x'` ... `'-z'` or a vector), with `head=` for a countersink or `cbore=(diameter, depth)`; a list of points makes several. `p.rod(point, direction, r, length, r2=None, op=JOIN)` is a round bar or cone. `p.spin(half_outline, point, direction, op)` is the general form.
- `p.word('OLGA', (x, y, z), '+y', 14)` cuts the name 0.6 deep into a flat face, readable from outside. Letters: O L G A R I N K.
- a second solid inside a part: `c = p.tool('Cavity')`, build `c` with the same features, then `p.combine(c, CUT)` (or `JOIN`, `COMMON`). Good for hollow shells and soft envelopes.
- `p.mirror('yz')` makes the left-hand part, `p.mirror('yz', join=True)` completes a half part.
- never touch `p.shape` and never import build123d in a part script: it would work here and fail in Fusion. `asm.py <gripper> lint` finds such places.
- Fusion stops when a cut removes nothing or when an edge pick is empty, the local version prints a NOTE. Treat a NOTE as an error.
- `must=False` on a fillet or chamfer that is only cosmetic. Put big rounds into the outline, not into edge fillets: outlines never fail.
- give every feature a plain name, people read them in the Fusion timeline.

## The table

`mechanical/<gripper>/table.py`, see the header of `asm.py` and `asm_fusion.py`. Every screw is in it. `FITS` lists the overlaps that are meant (thread in tapped hole, insert in plastic, meshing teeth), each with a reason.

```
python asm.py rail check            overlaps at every opening and gaps under 0.3 mm
python asm.py rail part "Spine Plate"      size, mass, two pictures in rail/shots
python asm.py rail render view.png iso open=70 hide=Cover*  cut=y<0
python asm.py rail mass
python asm.py rail lint             what would not work in Fusion, table mistakes, build steps without a text
```
Views: `front` looks at the motor side (from -Y), `back` looks at the camera side (from +Y).

Built parts are cached by the content of their scripts, a second run takes seconds.

## Print rules (PET-CF, 0.4 mm nozzle)

- state the print direction of every part in its script. No supports: overhang 45 degrees or bridge up to 12 mm, teardrop or `bridges()` for holes that start in the air.
- walls 1.6 mm or more (2.4 where screws press), ribs instead of thick blocks, first layer edge chamfer 0.4 to 0.6.
- layers must not carry the main pull. Allowed stress across layers is half of that along them (16 / 8 MPa short, 10 / 5 MPa held).
- holes: screw clearance +0.4 (M3 3.4, M4 4.5, M5 5.5, M6 6.6), bearing seat +0.05 to +0.1 and bonded, insert holes from `common/README_fasteners.md`.
- largest part must fit 210 x 210 x 210 mm.

## Machined parts

- flat plates milled from one or two faces, no holes from the side when possible: up to 200 x 200 x 15 mm in 6061 they fit the cheapest class of JLCCNC (ISO 2768-m).
- inside corners at least R1.6 up to 8 mm deep, R3 looks better and is cheaper. No threads smaller than M2.5, depth at most 3 x diameter.
- name the few features that need +/-0.02 to 0.05 in the script; everything else must work with +/-0.1 to 0.2. Fits come from bonding, reaming at home or setting against a gauge, not from an H7 on the drawing.

## What we learned about Fusion (asm_fusion.py takes care of it)

- Fusion works out the places of solids inside an imported STEP file late. A copy that is made before that shows them all at the origin of the part. `bring()` therefore fixes them right after the import, and `errors()` compares every inner solid with its file.
- Supplier files bring components with names like "body". Fusion then calls ours "body (1)" without a word. `_name()` renames the other one.
- An interference check needs at least two things to compare. An assembly with one group is checked part by part.
- A script that stops with an error is rolled back completely, also the parts that were already built. Build in several calls.
- Fusion cannot stretch a part. `springs.py` therefore cuts every spring into short pieces, and `moving('springs')` and `moving('ties')` let each piece slide a fixed share of the way. Together they look like a coil that gets shorter. Run `springs.py` again when a spring or its seat changes.
- Two joints can only be tied by a fixed ratio. The cam of OLGA Link has none, so `moving('cam')` adds two hidden bars. The angle between them changes like the angle of the cam, only slower. The rollers stay within 0.1 mm of the middle of their groove, until the last few degrees where the hand is parked.
- To move OLGA Link by a number, set `inR turn` or `cam turn`. Fusion ignores the value of some other joints, `outR turn` for example, as long as the cam is tied.
- The joint solver takes many ties on one joint of an arm and one tie on a joint inside a closed loop. Two ties on joints inside loops lock the whole hand, without a message.
- Fusion pins the first part of every new group to the group. Set `isGroundToParent = False`, or that part never moves.
- A sliding joint with a free direction stays fixed in space when its parent turns. The kit therefore draws a short line on the parent and lets the joint slide along it.
- `combine` works on one target body at a time. The kit does several one after the other.
- Colors darker than about 30 % look like black holes in the Fusion window, `colour()` makes them a little lighter.

## A whole gripper in Fusion

In a Fusion script, one call after the other because a single long call can run into the time limit:

```python
import asm_fusion as f
f.open_table('rail'); f.new_document()
f.parts('Jaw', 'Hub')                    # own parts by name, a few per call
f.bought(); f.build(); f.lock_parts(); f.joints()
f.pose(70); f.errors(70)                 # joints against the table, in mm
f.place(70); f.clashes()                 # Fusion's own interference check
```

## Files to pass on

`USE_MAKER = True` in `asm_fusion.py` puts the motor maker's own model into the Fusion file. That is good for checking the fit, but we may not pass that model on. The files in `link/cad`, `rail/cad` and `iris/cad` therefore come from a copy with our own motor model:

```python
import asm_fusion as f, export_fusion as x
f.open_table('link'); f.new_document(); x.open_copy()      # saves a copy named "OLGA Link open files", without the maker's motor
f.USE_MAKER = False; f.bought(); f.build()                 # next call
f.USE_MAKER = False; f.lock_parts(); f.joints(); f.errors(0)
print(x.makers_inside())                                   # must be empty
x.parts(OUT, mesh=False)                                   # one STEP file per part
x.whole(OUT, 'olga_link')                                  # the whole hand as STEP and f3d
```

`open_copy` turns the open document into the copy, so open the first document again afterwards. Then run `python clean_f3d.py olga_link.f3d` outside Fusion with Python 3.14 or newer. Fusion writes your user name into the file.

