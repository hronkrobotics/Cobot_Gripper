# Mechanics

Everything you can touch: print files, drawings of the metal parts and the build guides of both hands. You need this folder to build a hand.

> **Status: CAD and design complete, initial prototyping underway.** All sizes and strengths come from the CAD and from calculations.

| I want to | OLGA Link | OLGA Rail |
|---|---|---|
| **build the hand** | [build guide](link/BUILD.md) | [build guide](rail/BUILD.md) |
| print the parts | [print](PRINT.md#olga-link) | [print](PRINT.md#olga-rail) |
| order the metal parts | [drawings](ORDER_METAL.md#olga-link) | [drawings](ORDER_METAL.md#olga-rail) |
| open the hand in my own CAD program | [CAD files](link/cad) | [CAD files](rail/cad) |
| know why it looks like this | [design](link/DESIGN.md) | [design](rail/DESIGN.md) |

**In work:** [OLGA Iris](iris/DESIGN.md), a gripper with three fingers for round parts. CAD, print files and drawings are there, the build guide is not.

For both hands: [test print for hole sizes](print_coupon/README.md) · [camera, other fingers, adapter for a bigger UR robot](options/README.md) · [how exact each size must be](tolerances/README.md)

## What is in the folders

| Folder | What is in it |
|---|---|
| [link](link), [rail](rail) | One hand each: CAD scripts, `print` (STL files and finished plates), `drawings` (STEP, PDF and DXF of the metal parts), `cad` (the whole hand as STEP), `bench` (printed tools for building) |
| [common](common) | What both hands share: foot, robot plate, fingers, camera bracket, screws |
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

If you only want to look at a hand or change it in your own CAD program, open [olga_link.step](link/cad/olga_link.step) or [olga_rail.step](rail/cad/olga_rail.step), the whole hand with every part in its place. The folder `cad/step` of each hand has one file for each part that you print or order.

Motor, board, rails and screws in these files are our own simple models, not the files of the makers. The motor maker gives its own CAD file on the [motor page](https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html).

## Change a dimension

Example: another width of the seat for the bearings. You need Python with the packages from the [CAD kit](cadkit/README.md).

1. **Change the number** in `mechanical/link/params.py` or `params_body.py`, for the other hand in the folder `rail`.
2. **Check that nothing collides.** Go on only when it finds no overlap.

        python mechanical/cadkit/asm.py link check

3. **Make everything else new.** All commands, in the right order and with their times, are on the page [Tools](../dev/tools/README.md#the-order).

A change of only a hole or a wall needs steps 1, 4, 5, 7, 8, 12 to 16 and 18 to 20 of that page. A change of the drive, the springs or the length of an arm needs all of them. After that load the firmware again and home the hand.

Shared parts live in `common`. When you change one, do the steps for **both** hands and for `options`.

Do not edit `BUILD.md` or the tables between `<!-- table ... -->` marks by hand: [what is generated](../CONTRIBUTING.md#never-edit-these-by-hand).
