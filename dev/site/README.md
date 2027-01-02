# The website

[olga.hronk.ca](https://olga.hronk.ca). Plain HTML, CSS and JavaScript. No cookies, no visitor counter, and nothing is loaded from other servers.

## Look at it on your computer

```
python dev/site/build.py --serve
```

Then open http://127.0.0.1:8010. You need Python 3.11 or newer, no packages. A double click on `index.html` is not enough: the numbers and the docs are filled in by `build.py`.

`build.py` writes the finished site to `dev/site/_site`. Git ignores that folder. The script stops when a number has an unknown name, a link leads nowhere, a page breaks a rule of `rules.py` or a private word is on a page. With `--check` it also fails when a picture, the film, a report or a file on GitHub that a page links to is missing. Private words come from the list in the environment variable `OLGA_PRIVATE_PATTERNS`, the same one as for `dev/tools/check_repo.py`.

## What to change where

| To change | Edit |
|---|---|
| Front page | `index.html`, `js/page.js`. The clips in the row on top come from `tools/clips.py` |
| Build guide in 3D | `build.html` and its scripts in `js/`. The texts of the steps are in `steps.json` in the folder of each hand, for example `mechanical/link/steps.json` |
| Charts | `results.html`. The data come from `python dev/tools/results.py` |
| A document | the `.md` file itself. `build.py` makes a page from it |
| Which documents are shown, and their order | the list `DOCS` in `build.py` |
| Look of the document pages | `docs.html`, `js/docs.js` |
| Colors, type, spacing | the names at the top of `css/site.css` |
| Links under the title, end of the page | `MENU` and `FOOTER` in `build.py` |
| Address, server settings | `wrangler.jsonc`, and `ADDRESS` in `build.py` |

## Look

The pages are plain on purpose, like the page of a research paper: one white column, a title, short text beside pictures and films. The model is the [GELLO page](https://wuphilipp.github.io/gello_site/).

- `rules.py` knows the rules: colors, sizes and distances only by their names, no shadows, no gradients, no class or picture without a use, plain words. Every message says where, what, and how to correct it.
- `node dev/site/tools/check.mjs` opens every page in a real browser at three widths, plays the films, takes the hand apart, goes through build steps and reads the charts.
- `node dev/site/tools/check.mjs look` compares the pages with the pictures in `look/`. A new look has to be accepted by a person, with `--accept`.

## Numbers

Do not type a number into a page. Write its name in double braces, for example `{{link.mass_kg}}` or `{{pick.link_bin55_percent}}`. The names are in `dev/tools/numbers.json`, and `python dev/tools/text_numbers.py` fills that file from the CAD and the calculations.

## Documents

`render_md.py` turns Markdown into HTML. It knows headings, lists, tables, code, quotes, pictures and folded parts. A Mermaid chart becomes rows of boxes with arrows. A link to a file that has its own page here stays on the site, every other link goes to GitHub.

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
| `step`, `title`, `text` | needed. The site counts the steps from 1 without gaps, also when the numbers in the table have gaps |
| `tools`, `torque`, `warn` | optional, shown below the text |
| `view` | optional camera: angle round the gripper (90 is the front, 0 the right side, -90 the back), angle above the ground, distance (1 shows all, 0.6 is close). Without it the page turns to the back by itself when the new parts sit there |
| `open` | optional opening in mm for this step |
| `from` | optional direction the parts come from, x y z of the CAD. Without it they come the same way as in the exploded view |
| `parts` | optional names from `table.py`, `*` allowed. Moves these parts into this step |
| `explode` | optional, for the whole file: shift of a part in the exploded view, x y z in mm |

A step without a text shows the names of its new parts. The exporter prints a list of missing texts.

## 3D models

`python dev/site/tools/export_site_data.py` writes `models/` and the part lists in `data/` from the CAD tables. Do not edit them by hand. The motor is our own simplified model, not the file of the maker. After that, `node dev/site/tools/stills.mjs` draws the pictures `img/exploded_*.webp` for browsers without 3D, and `python dev/tools/hero_film.py` and `python dev/tools/renders.py` draw the film and the other pictures.

`vendor/three.bundle.js` holds the needed pieces of three.js 0.187. To make a new one: `esbuild three.entry.js --bundle --format=esm --minify --outfile=three.bundle.js`, with the package `three` installed. The two `meshopt_*.mjs` files are only used by the exporter. All are under the MIT license.

## Publish

```
python dev/site/build.py --check
node dev/site/tools/check.mjs
cd dev/site
npx wrangler deploy
```

It is a static Cloudflare Worker with the name `olga-gripper`. Only the owner of the account can publish.
