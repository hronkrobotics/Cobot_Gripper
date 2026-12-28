# Tools

Scripts for people who change the design. To build or use a hand you need nothing from here.

After a change of the CAD they make print files, prices, software, pictures, reports, website and texts fit together again. Start with [how to change a dimension](../../mechanical/README.md#change-a-dimension). All numbers that they handle are calculated.

## The order

```mermaid
flowchart LR
  cad[CAD] --> calc[Calculation]
  cad --> files[Print files and drawings]
  files --> bom[Parts list and build guide]
  calc --> soft[Software]
  calc --> sim[Simulation]
  soft --> expect[Expected test values]
  sim --> expect
  bom --> texts[Numbers in the texts]
  expect --> texts
  sim --> texts
  texts --> results[Results and reports]
  results --> web[Website]
```

An arrow means: the right box reads files that the left box writes. One path makes the files for building, the other one updates the software, the simulation and the test values. Both meet in the texts.

Run the commands in the main folder of the repository, from top to bottom. Where you see `link`, run the same command with `rail`, too.

| Step | Command | Time | What it does |
| --- | --- | --- | --- |
| 1 | `python mechanical/cadkit/asm.py link check` | 10 s | Looks for parts that collide. Repair them before you go on |
| 2 | `python mechanical/link/calc.py --json` | 30 s | Calculates forces, play and strength, writes `motion.json` |
| 3 | `python mechanical/cadkit/springs.py link` | not measured | Draws each spring at the length it has in the hand. Only the Fusion model uses these files |
| 4 | `python mechanical/cadkit/drawing.py link` | 30 s to 10 min | STEP files and drawings for the workshop |
| 5 | `python mechanical/cadkit/printing.py link` | 2 to 10 min | STL files and finished plates for the printers |
| 6 | `python mechanical/cadkit/export_robot.py link` | 10 s, plus a short test | Models of the hand for your own simulation |
| 7 | `python bom/make_bom.py` | 40 s | Parts list and prices |
| 8 | `python bom/make_sheet.py` | 5 s | The same list as an Excel file |
| 9 | `python software/update_from_cad.py` | a few minutes | Tables in the firmware, the PC package and the robot programs, then short tests |
| 10 | `python dev/simulation/mujoco/run_all.py --gripper link` | about 1 hour | Picks parts out of bins. Only when fingers, width or grip changed |
| 11 | `python dev/tests/update_expected.py` | 1 min | The values that the test plan expects |
| 12 | `python mechanical/cadkit/build_guide.py link` | not measured, plan 5 to 10 min | `BUILD.md`, its pictures, and the tables in the print and metal pages |
| 13 | `python dev/tools/text_numbers.py` | 2 min | Puts the new numbers into all pages and into the website data |
| 14 | `python dev/tools/pictures.py` | 15 s per picture | The pictures in `docs/img` |
| 15 | `python dev/tools/results.py` | under 1 min | All pages and charts in [Results](../../docs/results/README.md), from the result files. Also run it after each new result. It starts no simulation. With `--check` it changes nothing and says which page is older than its data |
| 16 | `python dev/site/tools/export_site_data.py` | not measured | 3D models, part lists and step texts of the website |
| 17 | `python dev/tools/renders.py`<br>`python dev/tools/mechanism_film.py`<br>`python dev/tools/hero_film.py run`, then `frames`, `film` and `stills` | not measured, many pictures | Large pictures and the picking film of the website and the report. Only when the look of a hand or the picking runs changed |
| 18 | `python docs/report/fig/report_figures.py`<br>`python docs/report/fig/paper_tables.py`<br>`python dev/tools/report.py` | not measured | The [paper](../../docs/report/OLGA_report.pdf) and the [data book](../../docs/report/OLGA_data_book.pdf), as PDF |
| 19 | `python dev/site/build.py --check` | not measured | Puts the website together in `dev/site/_site` and looks for dead links. It goes online by hand, see the [website page](../site/README.md) |
| 20 | `python dev/tools/check_repo.py` | 40 s | Says whether you can publish |

<!-- source: timed on one Windows PC in December 2026: steps 1 and 6 for OLGA Rail, step 2 without --json, step 4 for OLGA Link, steps 7, 8, 9, 11 and 13 with --check, step 20. Upper limit of step 4: mechanical/cadkit/DRAWINGS.md. Step 5: mechanical/cadkit/PRINTING.md. Step 10: dev/simulation/mujoco/README.md. Step 14: dev/tools/pictures.py. Step 12: about 15 s per picture, 13 and 24 pictures -->

The times are from one PC. A busy PC can need several times longer.

Did you change a shared part in `mechanical/common`? Then run steps 4 and 5 with `options`, too, and after step 12 `python mechanical/cadkit/build_guide.py options tables`.

**Before step 1, only if it applies to you:**

- You changed the OLGA board: run `python electrical/olga_board/3d/make_3d.py` first. It writes the shape of the board that the CAD uses.
- You changed the jaw or the shells of OLGA Rail: run `python mechanical/rail/fem_jaw.py 0`, `python mechanical/rail/fem_jaw.py 140` and `python mechanical/rail/fem_body.py side 140` before step 2. The calculation of OLGA Rail takes its stiffness from these three strength runs.

## Why this order

Each script reads files that an earlier one has written. If you skip a step, the later scripts usually still run, but with old numbers.

| Script | Reads | Writes |
| --- | --- | --- |
| `calc.py` | `params.py`, for OLGA Rail also `shots/fem_*.json` | `motion.json` |
| `drawing.py` | `table.py` | `drawings/`, with `machining.csv` |
| `printing.py` | `table.py`, `mechanical/print_settings/` | `print/`, with `parts.csv` and `PLATES.md` |
| `make_bom.py` | `table.py`, `parts.csv`, `machining.csv`, the board files | `bom/olga.json`, the lists and tables in `bom` |
| `make_sheet.py` | `bom/olga.json` | the Excel file |
| `update_from_cad.py` | `table.py`, `motion.json` | tables in `software/`, `CONTROL.md` |
| `run_all.py` | `table.py`, `motion.json` | `dev/simulation/mujoco/results/` |
| `update_expected.py` | `table.py`, `motion.json`, the firmware, the picking results | `dev/tests/expected.json`, tables in `dev/tests/` |
| `build_guide.py` | `table.py`, `steps.json`, `bom/olga.json`, `parts.csv`, `machining.csv` | `BUILD.md`, `guide/` |
| `text_numbers.py` | `calc.py`, `parts.csv`, `bom/olga.json`, `dev/tests/expected.json`, `numbers_*.json` of the simulations | `dev/tools/numbers.json`, all pages, `dev/site/data/facts.json` |
| `pictures.py` | the CAD, `docs/img/pictures*.json` | `docs/img/` |
| `results.py` | the result files of the calculations, simulations and tolerances | `docs/results/`, `dev/site/data/results.json` |
| `export_site_data.py` | `table.py`, `steps.json` | `dev/site/models/`, `dev/site/data/` |
| `report.py` | `dev/tools/numbers.json`, `docs/results/`, `docs/report/*.tex` | the two PDF files in `docs/report/` |
| `dev/site/build.py` | the pages in `dev/site/`, `dev/tools/numbers.json`, the `.md` files, the PDF files | `dev/site/_site/` |

`build_guide.py` writes `BUILD.md` new, so it must run before `text_numbers.py`. The other way round, old numbers from `guide_start.md` could come back.

## What you must install

You do not need all of it. Steps 1 to 4, 6 to 8 and 13 need only the first two lines.

| For | Install |
| --- | --- |
| All steps | Python 3.12 |
| All steps with CAD | `pip install build123d numpy scipy matplotlib shapely trimesh manifold3d vtk ezdxf openpyxl pillow mujoco` |
| Step 5 | The slicers Flash Studio and Bambu Studio. A slicer turns a shape into commands for a printer. `printing.py link check` works without them |
| Steps 9 and 11 | `pip install pyserial pytest`, a C++ compiler such as g++, and `lua` or `texlua` |
| Step 10 | `pip install -r dev/simulation/mujoco/requirements.txt` |
| Strength runs | `pip install -r dev/simulation/fea/requirements.txt` |
| Steps 12 and 14 | A second Python, version 3.13, with `bpy`, which is Blender as a Python package. Put its path into the environment variable `BPY_PYTHON`. See the top of [photo.py](../../mechanical/cadkit/photo.py) |
| Step 15 | `pip install numpy matplotlib` |
| Step 17 | The Python of the picking simulation, `imageio-ffmpeg`, and the second Python of steps 12 and 14 |
| Step 18 | numpy, matplotlib and LaTeX with `pdflatex`, for example MiKTeX |
| Step 20 | git |

An environment variable is a setting that you give to a program before you start it.

## Numbers in the texts

Do not type a number of the hand into a page. Write a mark, and `text_numbers.py` fills it in:

    The hand weighs <!--=link.mass_kg-->1.29<!--/--> kg.

GitHub shows only the number. `python dev/tools/text_numbers.py --list grip` shows all marks with the word "grip", their values and where they come from. A question mark on a page means that the number is not calculated yet.

## Before you publish

    python dev/tools/check_repo.py

It lists files and lines, and the last line says whether you can publish. It changes nothing.

| Word in the list | Meaning |
| --- | --- |
| `REPAIR` | Must be repaired before you publish. The exit code is then 1 |
| `LOOK` | Often fine. Read the line and decide |
| `HINT` | Files that nobody seems to need |

It looks for broken links, private words, models of makers that you may not pass on, files that are too big, broken charts and unknown numbers. These options help you to work through the list:

- `--areas` sorts the list by folder.
- `--all` shows every line, also the ones it shortens.
- `links mermaid`, or other names of checks, runs only these.
- `--cad` lists every CAD, mesh and PDF file with the script that writes it.
- `--numbers` also works out all numbers again. That takes 2 minutes more.

You can keep a list of your own private words outside of the repository. Put its path into the environment variable `OLGA_PRIVATE_PATTERNS`. Each line holds a name, a tab and a search pattern (a Python regular expression).

The script cannot find everything. It does not read text inside pictures, and it does not know the license of a model.
