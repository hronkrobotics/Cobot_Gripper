# Mechanics

Everything you can touch: print files, drawings of the metal parts and the build guides of all three hands. You need this folder to build a hand.

> **Status: CAD and design complete, initial prototyping underway.** All sizes and strengths come from the CAD and from calculations.

| I want to | OLGA Link, two fingers | OLGA Rail, two fingers | OLGA Iris, three fingers |
|---|---|---|---|
| **build the hand** | [build guide](link/BUILD.md) | [build guide](rail/BUILD.md) | [build guide](iris/BUILD.md) |
| print the parts | [print](PRINT.md#olga-link) | [print](PRINT.md#olga-rail) | [print](PRINT.md#olga-iris) |
| order the metal parts | [drawings](ORDER_METAL.md#olga-link) | [drawings](ORDER_METAL.md#olga-rail) | [drawings](ORDER_METAL.md#olga-iris) |
| open the hand in my own CAD program | [CAD files](link/cad) | [CAD files](rail/cad) | [CAD files](iris/cad) |
| know why it looks like this | [design](link/DESIGN.md) | [design](rail/DESIGN.md) | [design](iris/DESIGN.md) |

For all hands: [test print for hole sizes](print_coupon/README.md) · [how exact each size must be](tolerances/README.md) · [adapter for a bigger UR robot](options/README.md#adapter-for-ur20-and-ur30)

For OLGA Link and OLGA Rail: [camera and other fingers](options/README.md)

## What is in the folders

| Folder | What is in it |
|---|---|
| [link](link), [rail](rail), [iris](iris) | One hand each: CAD scripts, `print` (STL files and finished plates), `drawings` (STEP, PDF and DXF of the metal parts), `cad` (the whole hand as STEP), `bench` (printed tools for building, only Link and Rail) |
| [common](common) | What the hands share: foot, robot plate, screws. Link and Rail also share fingers and camera bracket |
| [options](options/README.md) | Optional parts with their print files and drawing |
| [print_coupon](print_coupon/README.md), [print_settings](print_settings/README.md) | Test print, and settings for the slicers |

For people who change the CAD: [cadkit](cadkit/README.md) turns it into files, [tolerances](tolerances/README.md) says how much a size may vary, [bought](bought) holds the shapes of bought parts.

## How the CAD works

There is no drawing that somebody pulls with a mouse. Every part is a short Python script, and all sizes of a hand stand in `params.py` and `params_body.py`. Scripts make everything else from them. You do not need Fusion or any other CAD program.

```mermaid
flowchart LR
  P[params.py] --> C[Part scripts]
  C --> T[Table of the hand]
  T --> K[Overlap check]
  T --> S[Print files]
  T --> D[Drawings]
  T --> G[Build guide]
  T --> N[Numbers in all pages]
```

Change one number on the left, and all boxes on the right can be made new. Nobody types the same size twice.

If you only want to look at a hand or change it in your own CAD program, open [olga_link.step](link/cad/olga_link.step), [olga_rail.step](rail/cad/olga_rail.step) or [olga_iris.step](iris/cad/olga_iris.step), the whole hand with every part in its place. Beside it is the same hand as a Fusion file (`.f3d`), and the folder `cad/step` has one file for each part that you print or order.

Motor, board, rails and screws in these files are our own simple models, not the files of the makers. The motor maker gives its own CAD file on the [motor page](https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html).

## Change a dimension

Example: another width of the seat for the bearings. You need Python with the packages from the [CAD kit](cadkit/README.md).

1. **Change the number** in `mechanical/link/params.py` or `params_body.py`, for another hand in the folder `rail` or `iris`.
2. **Check that nothing collides.** Go on only when it finds no overlap.

        python mechanical/cadkit/asm.py link check

3. **Make everything else new.** All commands, in the right order and with their times, are on the page [Tools](../dev/tools/README.md#the-order).

A change of only a hole or a wall needs steps 1, 4, 5, 7, 8, 12 to 16 and 18 to 20 of that page. A change of the drive, the springs or the length of an arm needs all of them. After that load the firmware again and home the hand.

Shared parts live in `common`. When you change one, do the steps for **all** hands and for `options`.

Do not edit `BUILD.md` or the tables between `<!-- table ... -->` marks by hand: [what is generated](../CONTRIBUTING.md#never-edit-these-by-hand).
