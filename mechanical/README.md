# Mechanics

Everything you can touch: the printed and the metal parts of both hands, their drawings, print files and build guides.

> **Status: designed, not built, not tested.** All sizes and strengths come from the CAD and from calculations.

![OLGA Link on the left, OLGA Rail on the right](../docs/img/both_hero.jpg)

| I want to | Go to |
|---|---|
| build a hand | [OLGA Link](link/BUILD.md) or [OLGA Rail](rail/BUILD.md) |
| print the parts | [PRINT.md](PRINT.md) |
| order the metal parts | [ORDER_METAL.md](ORDER_METAL.md) |
| add a camera, other fingers or a bigger UR robot | [options](options/README.md) |
| open a whole hand in my own CAD program | [OLGA Link files](link/cad) or [OLGA Rail files](rail/cad) |
| know which sizes matter and how exact they must be | [Tolerances](tolerances/README.md) |
| know why it looks like this | [OLGA Link design](link/DESIGN.md), [OLGA Rail design](rail/DESIGN.md), [subsystems](../subsystems/README.md) |
| buy screws, bearings and the motor | [parts list](../bom/README.md) |
| change the CAD | [below](#change-a-dimension) and [CAD kit](cadkit/README.md) |

## What is in the folders

| Folder | What is in it |
|---|---|
| [link](link), [rail](rail) | One hand each. The CAD scripts, `steps.json` with the text of the build steps, and these folders: `drawings` (STEP, PDF and DXF of the metal parts), `print` (STL files and finished plates), `cad` (the whole hand as STEP and as a Fusion archive), `guide` (pictures of the steps), `bench` (printed tools for building) |
| [common](common) | Parts that both hands share: foot, robot plate, fingers, camera bracket, screws |
| [options](options/README.md) | Optional parts with their print files and drawing |
| [tolerances](tolerances/README.md) | How much every size may vary, by material and way of making, and what that does to the fits |
| [print_coupon](print_coupon/README.md) | Test print for hole sizes |
| [print_settings](print_settings/README.md) | Settings for the slicers |
| [cadkit](cadkit/README.md) | The scripts that turn the CAD into files: check, print, drawings, pictures, guide |
| [bought](bought) | Shapes of parts that we buy, to check that all fits |
| [design](design) | Early studies. Partly out of date, kept to show how we got here |

The folders `fusion`, `core_demo`, `fingers_demo` and `shared_demo` are older trials. You do not need them.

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

If you only want to look at a hand or change it in your own CAD program, take the files in the folder `cad` of the hand:

| File | What it is |
|---|---|
| [olga_link.step](link/cad/olga_link.step), [olga_rail.step](rail/cad/olga_rail.step) | The whole hand, every part in its place. Opens in nearly every CAD program |
| [olga_link.f3d](link/cad/olga_link.f3d), [olga_rail.f3d](rail/cad/olga_rail.f3d) | The whole hand for Autodesk Fusion, with sketches, features and joints that you can change |
| `step` | One STEP file for each part that you print or order |

Motor, board, rails and screws in these files are our own simple models, not the files of the makers. The motor maker gives its own CAD file on the [motor page](https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html).

## Change a dimension

Example: another width of the seat for the bearings. You need Python with the packages from the [CAD kit](cadkit/README.md).

1. **Change the number** in `mechanical/link/params.py` or `params_body.py`, for the other hand in the folder `rail`.
2. **Check that nothing collides.** Go on only when it finds no overlap.

        python mechanical/cadkit/asm.py link check

3. **Make everything else new.** All commands, in the right order and with their times, are on the page [Tools](../tools/README.md#the-order).

A change of only a hole or a wall needs steps 1, 4, 5, 7, 8 and 12 to 16 of that page. A change of the drive, the springs or the length of an arm needs all of them. After that load the firmware again and home the hand.

Shared parts live in `common`. When you change one, do the steps for **both** hands and for `options`.

Do not edit `BUILD.md` or the tables between `<!-- table ... -->` marks by hand. The text around the steps is in `guide_start.md` and `guide_end.md`, the steps are in `steps.json`.
