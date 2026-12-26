# The project page

One page, `index.html` in the root of the repository, plus this folder. Plain HTML, CSS and JavaScript, no build step, no cookies, no visitor counter. The only thing loaded from elsewhere is the Barlow typeface (Google Fonts).

## Look at it on your computer

```
python -m http.server 8000
```

Run it in the root of the repository and open http://localhost:8000. A double click on `index.html` is not enough, because browsers do not load data files from the disk.

Useful addresses: `/?g=rail&step=4#model` opens step 4 of OLGA Rail. `g` is `rail` or `link`, `open` is the opening in mm, `apart` is 0 to 100, `c` is `real`, `same` or `made`.

## What to change where

| To change | Edit |
|---|---|
| Title, names of the two grippers, address of the repository and the page, author, license | `data/config.json`, nowhere else |
| Short texts, table, link list, safety notes | `data/facts.json` |
| Charts and records under "Tests and results" | not by hand, see [Tests and results](#tests-and-results) |
| Numbers and costs | not by hand, see [Numbers](#numbers) |
| Longer texts and the order of the sections | `index.html` |
| Texts of the build steps | `mechanical/rail/steps.json` and `mechanical/link/steps.json`, format below |
| Plain names of parts | `content/part_names.json` |
| Sizes in the two line drawings | nothing. `stamp.py` reads them from `params.py` of both hands and writes `data/mechanisms.json` |
| Colors, type, spacing | top of `style.css`, light first, dark below |

Texts can hold values: `{rail.name}`, `{title}`, `{mass.link}` (gives "1.26 kg"). In `index.html`, `data-t="mass.link"` on an element does the same.

## Update everything, about 3 minutes

Needs the Python of the CAD kit (numpy, scipy, build123d, Pillow), Node 22 or newer, and Edge or Chrome.

```
python tools/text_numbers.py               numbers of the CAD, the calculations and the parts list into facts.json
python site/tools/export_site_data.py      3D models and part lists from mechanical/rail and mechanical/link
node site/tools/stills.mjs                 pictures: top of the page, link preview, every build step
python tools/results.py                    charts and records of the section "Tests and results"
python site/tools/stamp.py                 cost rows, sizes of the line drawings, texts into index.html, web pictures, checks
```

- Only one gripper: `export_site_data.py rail`. Another folder with a `table.py`: `export_site_data.py rail=C:/some/folder`. The page then says that the model is not the final one. Only `mechanical/rail` and `mechanical/link` count as the real ones.
- Only new step texts: `export_site_data.py --steps`. It leaves the 3D model as it is.
- `stamp.py --check` changes nothing and lists what is still open, also when mass or opening on the page differ from the CAD. Set `"draft": false` in `facts.json` when numbers and 3D models are final. Until then both hands are marked as an older model.
- The model stays under 3 MB: if needed, the exporter thins round shapes a bit more. `--max-mb 2` for less.

`data/rail.json`, `data/link.json`, `data/mechanisms.json`, `data/results.json`, `models/` and the pictures `img/still_*` are written by these tools. Do not edit them.

## Build steps

`mechanical/<gripper>/steps.json`. Every part has a step number in `table.py` (the last value in `CH`). The text for that number goes here. `content/steps_example.json` is a working example.

```json
{
  "steps": [
    {
      "step": 3,
      "title": "Fix the motor",
      "text": "Push the motor plate over the two pins. Tighten the screws crosswise.",
      "tools": ["2.5 mm hex key"],
      "torque": "M3: 1.0 N m",
      "warn": "Keep the plug on the side of the electronics box.",
      "view": [-122, 17, 0.8],
      "open": 0,
      "from": [0, -1, 0],
      "parts": ["Motor Plate", "m3x10*"]
    }
  ],
  "explode": { "Front Cover": [0, 180, 0] }
}
```

| Entry | Meaning |
|---|---|
| `step`, `title`, `text` | needed. The page counts the steps from 1 without gaps, also when the numbers in the table have gaps |
| `tools`, `torque`, `warn` | optional, shown below the text |
| `view` | optional camera: angle round the gripper (90 is the front, 0 the right side, -90 the back), angle above the ground, distance (1 shows all, 0.6 is close). Without it the page turns to the back by itself when the new parts sit there |
| `open` | optional opening in mm for this step |
| `from` | optional direction the parts come from, x y z of the CAD. Without it they come the same way as in the exploded view |
| `parts` | optional names from `table.py`, `*` allowed. Moves these parts into this step |
| `explode` | optional, for the whole file: shift of a part in the exploded view, x y z in mm |

A step without a text shows the names of its new parts. The exporter prints a list of missing texts.

## Numbers

`numbers` in `facts.json`: every entry has `label`, `unit`, `link`, `rail` and, if wanted, `text` and `digits`. `hero` and `table` say which ones appear at the top and in the table, and in which order.

With `"from": "mass_kg"` you never type the value: `tools/text_numbers.py` looks up `link.mass_kg` and `rail.mass_kg` in `tools/numbers.json` and writes both. Entries without `from` are typed by hand. The line `about` at the top of the file says where they come from.

`cost.rows`: every row names the groups or single items of `bom/olga.json` that belong to it. `stamp.py` adds them up in C$ and checks that no item is left out.

`cost.chart` names the entries of `numbers` that stand as bars below the cost table.

Pictures: put them into `site/img`, or give `from` (a file in the repository) and `stamp.py` makes a small web copy at `src`. A picture that does not exist yet leaves no hole in the page. The two pictures under the line drawings come from the list `docs/img/pictures_web.json`, `tools/pictures.py` renders them.

## Tests and results

`python tools/results.py` writes `data/results.json` together with the pages in `docs/results`. `results.js` draws it. No number is typed by hand, and a new result appears after you run the command again.

- Each chart is one campaign of `docs/results`, with the same question as its title. The list `CHARTS` in [website.py](../tools/results/website.py) says which campaigns have a chart here, and in which order.
- A chart has one of three forms: `dots` against a limit, `bars` (also below zero), or `lines` over an axis. The head of `website.py` describes them.
- A result that belongs to older parts or to an older run shows no number. Its question stands under "Runs that are not final yet", with the reason. If only one of the two hands is final, the chart shows this hand and says that the other one still waits.
- All other campaigns stand in the list "All records", with their answer and a link.
- Mouse, finger and keyboard show the same values. Every chart also has a table under "Numbers".
- `python tools/results.py --check` says when `data/results.json` is older than its data. `stamp.py --check` lists the final runs that are still to do.

## How the 3D model works

`export_site_data.py` reads the gripper table through `mechanical/cadkit/asm.py`. The GLB holds one node per part, and equal parts share one mesh. The JSON holds the way of every moving group at 21 openings. Turns are stored as one angle that counts on over full turns, so `viewer.js` can go smoothly from one opening to the next. Springs are stretched groups.

"Same in both" is not typed in by hand. The exporter compares size, volume, surface and way of making of all parts of both grippers. While one of the two is only a sample model, the page leaves this comparison out.

`vendor/three.bundle.js` holds the needed pieces of three.js 0.187. To make a new one: `esbuild three.entry.js --bundle --format=esm --minify --outfile=three.bundle.js`, with the package `three` installed. The two `meshopt_*.mjs` files are only used by the exporter. All are under the MIT license.

If a browser has no WebGL, the page shows the pictures of the build steps instead.
