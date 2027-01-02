"""Build the website into dev/site/_site and check it. Standard library only.

    python dev/site/build.py                 build and check
    python dev/site/build.py --check         the same, and fail when a picture or a report is still missing
    python dev/site/build.py --serve         build, then show it on http://127.0.0.1:8010
    python dev/site/build.py --serve --port 9000

A page writes a number as {{link.mass_kg}}. It comes from dev/site/data/facts.json (the value whose "from" is mass_kg)
or, when it is not there, from dev/tools/numbers.json. An unknown name stops the build. So does a page that breaks a rule of rules.py.
"""

from __future__ import annotations

import argparse
import fnmatch
import functools
import hashlib
import html
import http.server
import json
import os
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

import rules
from render_md import Renderer

SITE = Path(__file__).resolve().parent
REPO = SITE.parents[1]
OUT = SITE / "_site"
ADDRESS = "https://olga.hronk.ca/"
HANDS = ("link", "rail", "iris")
GITHUB = "https://github.com/hronkrobotics/Cobot_Gripper"
PAGES = ("index.html", "build.html", "docs.html", "results.html", "404.html")
FOLDERS = ("css", "js", "fonts", "img", "video", "models", "data", "vendor")
SKIP = ("three.entry.js", "meshopt_encoder.mjs", "meshopt_simplifier.mjs", "stills", ".*", "_*")
REPORTS = ("docs/report/OLGA_report.pdf", "docs/report/OLGA_data_book.pdf")
STAND_IN_FILM = REPO / "dev/simulation/mujoco/results/link/media/picking.mp4"
TEXT = {".html", ".css", ".js", ".mjs", ".json", ".svg", ".txt", ".xml", ".md"}

# The docs, in reading order: group, name in the address, title in the menu, file.
DOCS = (
    ("Start", "start", "Start here", "START_HERE.md"),
    ("Start", "safety", "Safety", "SAFETY.md"),
    ("Start", "safety-details", "Safety, all details", "docs/safety_details.md"),
    ("Start", "how-it-works", "How the hands work", "docs/how_it_works/README.md"),
    ("Build", "build-link", "Build OLGA Link", "mechanical/link/BUILD.md"),
    ("Build", "build-rail", "Build OLGA Rail", "mechanical/rail/BUILD.md"),
    ("Build", "build-iris", "Build OLGA Iris", "mechanical/iris/BUILD.md"),
    ("Parts", "parts", "Parts and prices", "bom/README.md"),
    ("Parts", "parts-link", "Parts for OLGA Link", "bom/OLGA_LINK.md"),
    ("Parts", "parts-rail", "Parts for OLGA Rail", "bom/OLGA_RAIL.md"),
    ("Parts", "parts-iris", "Parts for OLGA Iris", "bom/OLGA_IRIS.md"),
    ("Parts", "parts-board", "Parts for the board", "bom/BOARD.md"),
    ("Parts", "tools", "Tools", "bom/TOOLS.md"),
    ("Parts", "print", "Print the parts", "mechanical/PRINT.md"),
    ("Parts", "test-coupon", "Print a test coupon first", "mechanical/print_coupon/README.md"),
    ("Parts", "metal", "Order the metal parts", "mechanical/ORDER_METAL.md"),
    ("Electronics", "board", "The controller board", "electrical/olga_board/README.md"),
    ("Electronics", "board-pcb", "Build it as a PCB", "electrical/olga_board/BUILD_PCB.md"),
    ("Electronics", "board-perfboard", "Build it on perfboard", "electrical/olga_board/BUILD_PERFBOARD.md"),
    ("Software and robot", "software", "Software overview", "software/README.md"),
    ("Software and robot", "firmware", "Firmware and first start", "software/firmware_ak/README.md"),
    ("Software and robot", "pc", "Use it from a PC", "software/host/README.md"),
    ("Software and robot", "dobot-cr3", "Dobot CR3", "software/robot/dobot_cr3/README.md"),
    ("Software and robot", "universal-robots", "Universal Robots", "software/robot/ur/README.md"),
    ("Software and robot", "ros2", "ROS 2", "software/ros2/README.md"),
    ("Software and robot", "registers", "Command and status list", "software/registers/README.md"),
    ("Test and background", "tests", "Bench tests", "dev/tests/README.md"),
    ("Test and background", "simulation", "Simulation", "dev/simulation/README.md"),
    ("Test and background", "decisions", "Design decisions", "docs/decisions.md"),
)
MORE_DOCS = (
    ("All results in charts", "../results.html"),
    ("CAD and drawings", f"{GITHUB}/tree/main/mechanical"),
    ("Test sheets", f"{GITHUB}/tree/main/dev/tests/protocols"),
    ("Everything on GitHub", GITHUB),
)

# The row of links under the title, and the end of every page.
MENU = (("", "OLGA"), ("build.html", "Build guide"), ("docs.html", "Docs"), ("results.html", "Results"), (GITHUB, "Code"))
FOOTER = f'<footer><div class="column"><p>OLGA is open source under the MIT license. Print it, change it, share it. <a href="{GITHUB}">Code and files</a></p></div></footer>'

# Words that must never be on the site: folders of a private computer, mail addresses, and the private list of the author
# (the same file that dev/tools/check_repo.py reads: name, tab, regular expression. It is never in the repository).
LOCAL = r"[A-Za-z]:[\\/]{1,2}[U]sers[\\/]|/c/[U]sers/"
MAIL = r"[\w.+-]+@(?:gmail|outlook|hotmail|yahoo|icloud|hronk)\.\w+"


def private_rules() -> tuple[re.Pattern, re.Pattern]:
    """One rule for texts, one for pictures, films and PDF files, where short words can turn up by chance."""
    own, place = [], os.environ.get("OLGA_PRIVATE_PATTERNS")
    if place:
        own = [line.split("\t", 1)[1].strip() for line in read(Path(place)).splitlines() if "\t" in line and not line.startswith("#")]
    else:
        print("  note: OLGA_PRIVATE_PATTERNS is not set, only the general private words were looked for")
    return re.compile("|".join([LOCAL, MAIL, *(f"(?:{p})" for p in own)]), re.I), re.compile(LOCAL, re.I)


problems: list[str] = []
missing: list[str] = []


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


# Numbers


def numbers() -> dict[str, str]:
    """Every number a page may use, as text."""
    found: dict[str, str] = {}

    def text(value, digits) -> str:
        return f"{value:,.{int(digits or 0)}f}" if isinstance(value, (int, float)) else str(value)

    for name, entry in json.loads(read(REPO / "dev/tools/numbers.json")).items():
        if not isinstance(entry.get("value"), list):
            found[name] = entry.get("words") or text(entry["value"], entry.get("digits"))
    for key, entry in json.loads(read(SITE / "data/facts.json"))["numbers"].items():
        for hand in HANDS:
            if hand in entry:
                value = text(entry[hand], entry.get("digits"))
                found[f"{hand}.{key}"] = value
                if entry.get("from"):
                    found[f"{hand}.{entry['from']}"] = value
    lists = json.loads(read(REPO / "bom/olga.json"))["lists"]
    for hand in HANDS:                  # the price on a page is the total of the parts list
        total = text(lists[hand]["total"], 0)
        if found[f"{hand}.cost_all_cad"] != total:
            missing.append(f"the price of {hand} is {found[f'{hand}.cost_all_cad']}, the parts list says {total}. Run dev/tools/text_numbers.py")
    return found


def menu(page: str) -> str:
    root = "/" if page == "404.html" else ""            # the error page can turn up in any folder
    here = lambda address: ' aria-current="page"' if address == page else ""
    return '<nav class="links" aria-label="Pages">' + "".join(f'<a href="{address if "://" in address else (root + address) or "./"}"{here(address)}>{title}</a>' for address, title in MENU) + "</nav>"


UNIT = re.compile(r"(?<=\d) (?=(?:%|°C|mm|cm|m|N|MPa|kg|g|s|V|A|W|Hz|kHz|hours|minutes|steps|times)(?![\w/]))")


def tight(page: str) -> str:
    """A number and its unit stay on one line. Commands and scripts are left alone."""
    parts, still = [], 0
    for part in re.split(r"(<[^>]*>)", page):
        if part.startswith("<"):
            if found := re.match(r"<(/?)(?:pre|code|script|style|title)\b", part):
                still += -1 if found[1] else 1
        elif not still:
            part = UNIT.sub("\u00a0", part)
        parts.append(part)
    return "".join(parts)


def fill(text: str, values: dict[str, str], where: str) -> str:
    def one(m: re.Match) -> str:
        if m[1] not in values:
            problems.append(f"{where}: no number is called {m[1]}")
            return "?"
        return values[m[1]]

    return re.sub(r"\{\{\s*([\w.]+)\s*\}\}", one, text)


# Docs


def picture_size(path: Path) -> str:
    """Width and height for the img tag, so that the page does not jump while it loads."""
    data = path.read_bytes()[:200_000]
    size = None
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        size = struct.unpack(">II", data[16:24])
    elif data[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(data) and data[i] == 0xFF:
            if data[i + 1] in (0xC0, 0xC1, 0xC2):
                height, width = struct.unpack(">HH", data[i + 5 : i + 9])
                size = (width, height)
                break
            i += 2 + struct.unpack(">H", data[i + 2 : i + 4])[0]
    elif data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        kind = data[12:16]
        if kind == b"VP8X":
            size = tuple(int.from_bytes(data[at : at + 3], "little") + 1 for at in (24, 27))
        elif kind == b"VP8 ":
            size = tuple(v & 0x3FFF for v in struct.unpack("<HH", data[26:30]))
        elif kind == b"VP8L":
            bits = int.from_bytes(data[21:25], "little")
            size = ((bits & 0x3FFF) + 1, (bits >> 14 & 0x3FFF) + 1)
    return f' width="{size[0]}" height="{size[1]}"' if size else ""


def real_sizes(text: str) -> str:
    """Give every picture of a page the width and height of its file."""
    def one(m: re.Match) -> str:
        src = re.search(r'\bsrc="([^"]+)"', m[0])
        path = OUT / src[1] if src else None
        if not path or not path.is_file() or path.suffix == ".svg":
            return m[0]
        return re.sub(r'\s(?:width|height)="\d+"', "", m[0]).replace("<img", f"<img{picture_size(path)}", 1)

    return re.sub(r"<img\b[^>]*>", one, text)


def build_docs(shell: str) -> None:
    by_file = {file: name for _, name, _, file in DOCS}
    shell = re.sub(r'(\b(?:href|src|srcset)=")(?!https?:|#|data:|\.\./)(?:\./)?', r"\1../", shell)
    for index, (_, name, title, file) in enumerate(DOCS):
        base = (REPO / file).parent

        def inside(address: str) -> tuple[Path | None, str]:
            path, _, anchor = address.partition("#")
            full = (base / unquote(path)).resolve()
            return (full if full.is_relative_to(REPO) else None), (f"#{anchor}" if anchor else "")

        def link(address: str) -> str:
            if re.match(r"(https?:|mailto:|#)", address):
                return address
            full, anchor = inside(address)
            if full is None or not full.exists():
                missing.append(f"{file}: link to {address}, which does not exist")
                return f"{GITHUB}/blob/main/{file}"
            path = full.relative_to(REPO).as_posix()
            if path in by_file:
                return f"{by_file[path]}.html{anchor}"
            kind = "tree" if full.is_dir() else "blob"
            return f"{GITHUB}/{kind}/main/{path}".removesuffix("/.") + anchor

        def picture(address: str) -> tuple[str, str]:
            if re.match(r"https?:", address):
                problems.append(f"{file}: picture from another server, {address}")
                return address, ""
            full, _ = inside(address)
            if full is None or not full.is_file():
                missing.append(f"{file}: picture {address} does not exist")
                return "../img/favicon.svg", ""
            path = full.relative_to(REPO).as_posix()
            target = OUT / "docs/files" / path
            if not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(full, target)
            return f"files/{path}", picture_size(full)

        page = Renderer(link, picture).page(read(REPO / file))

        heading = re.search(r"<h1\b[^>]*>.*?</h1>", page.html, flags=re.S)       # the title of the document moves to the top of the page
        head, article = (heading[0], page.html.replace(heading[0], "", 1)) if heading else (f"<h1>{html.escape(title)}</h1>", page.html)

        listed, group = "", None
        for g, n, t, _ in DOCS:
            if g != group:
                listed += ("</ul>" if group else "") + f"<h2>{g}</h2><ul>"
                group = g
            listed += f'<li><a href="{n}.html"{" aria-current=" + chr(34) + "page" + chr(34) if n == name else ""}>{html.escape(t)}</a></li>'
        listed += "</ul><h2>More</h2><ul>" + "".join(f'<li><a href="{a}">{t}</a></li>' for t, a in MORE_DOCS) + "</ul>"

        heads = [h for h in page.headings if h[0] in (2, 3)]
        if len(heads) > 24:
            heads = [h for h in heads if h[0] == 2]
        toc = "<details><summary>On this page</summary><ul>" + "".join(f'<li><a href="#{a}">{html.escape(t)}</a></li>' for _, a, t in heads) + "</ul></details>" if len(heads) > 1 else ""

        after = f'<p><a href="{GITHUB}/blob/main/{file}">This page on GitHub</a>'
        if index + 1 < len(DOCS):
            after += f' · Next: <a href="{DOCS[index + 1][1]}.html">{html.escape(DOCS[index + 1][2])}</a>'
        text = shell.replace("<!-- docs:title -->", html.escape(title)).replace("<!-- docs:head -->", head).replace("<!-- docs:menu -->", listed).replace("<!-- docs:toc -->", toc)
        text = text.replace("<!-- docs:article -->", article + after + "</p>").replace(f"{ADDRESS}docs.html", f"{ADDRESS}docs/{name}.html")
        write(OUT / f"docs/{name}.html", text)


# Finish and check


def add_versions() -> None:
    """Add ?v= to our css, js and data addresses, so that a browser never mixes an old file with a new page."""
    names = {p.relative_to(OUT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()[:8] for f in ("css", "js", "vendor", "data", "models") for p in (OUT / f).rglob("*") if p.is_file()}
    everything = hashlib.sha256("".join(sorted(names.values())).encode()).hexdigest()[:8]
    for page in OUT.rglob("*.html"):
        write(page, re.sub(r'((?:href|src)=")((?:\.\./)*)((?:css|js)/[\w./-]+)(")', lambda m: f"{m[1]}{m[2]}{m[3]}?v={everything}{m[4]}", read(page)))
        text = read(page)
        write(page, re.sub(r'(from\s*"(?:\.\.?/)+(?:js|vendor)/[\w./-]+)(")', rf"\1?v={everything}\2", text))
    for script in (OUT / "js").rglob("*.js"):
        text = re.sub(r'(\b(?:from|import)\s*\(?\s*["\'])(\.{1,2}/[\w./-]+\.m?js)(["\'])', rf"\1\2?v={everything}\3", read(script))
        write(script, text)


def check_links() -> None:
    ids = {p: set(re.findall(r'\bid="([^"]+)"', read(p))) for p in OUT.rglob("*.html")}
    for page in ids:
        text = re.sub(r"<!--.*?-->", "", read(page), flags=re.S)
        where = page.relative_to(OUT).as_posix()
        addresses = re.findall(r'\b(?:href|src|poster)="([^"]+)"', text)
        addresses += [part.split()[0] for found in re.findall(r'\bsrcset="([^"]+)"', text) for part in found.split(",")]
        for address in addresses:
            parts = urlsplit(html.unescape(address))
            if parts.scheme or parts.netloc:
                if parts.scheme == "http" and "127.0.0.1" not in parts.netloc:
                    print(f"  note: {where} links to {address} without https")
                continue
            target = page if not parts.path else ((OUT / unquote(parts.path).lstrip("/")) if parts.path.startswith("/") else (page.parent / unquote(parts.path))).resolve()
            if target.is_dir():
                target = target / "index.html"
            if not target.is_file():
                (missing if re.search(r"\.(webp|mp4|jpg|png|pdf)$", parts.path) else problems).append(f"{where}: {address} does not exist")
            elif parts.fragment and target in ids and "?" not in address and unquote(parts.fragment) not in ids[target] and target.name not in ("build.html", "results.html"):
                missing.append(f"{where}: no place called #{parts.fragment} in {target.name}")
        for tag in re.findall(r"<img\b[^>]*>", text):
            if not re.search(r'\balt="', tag):
                problems.append(f"{where}: picture without alt text, {tag[:90]}")


def check_github() -> None:
    """Every link to a file or folder of our repository must exist there, with the same capital letters."""
    try:
        out = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=REPO, capture_output=True, encoding="utf-8", check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return print("  note: git is not there, the links to GitHub were not checked")
    files = {f for f in out.splitlines() if (REPO / f).exists()}
    there = files | {p.as_posix() for f in files for p in Path(f).parents} | {""}
    for page in [*OUT.rglob("*.html"), *(OUT / "data").glob("*.json")]:
        text, where = read(page), page.relative_to(OUT).as_posix()
        found = {unquote(m) for m in re.findall(rf"{re.escape(GITHUB)}/(?:blob|tree)/main/?([^\"'#?<>\s]*)", text)}
        if page.suffix == ".json":                      # the scripts make links of these
            for name, place in set(re.findall(r'"(docs/[\w-]+\.html)(?:#([^"]*))?"', text)):
                target = OUT / name
                if not target.is_file():
                    problems.append(f"{where}: {name} does not exist")
                elif place and f'id="{place}"' not in read(target):
                    missing.append(f"{where}: no place called #{place} in {name}")
            text = re.sub(r'"docs/[\w-]+\.html[^"]*"', '""', text)
            found |= set(re.findall(r'"((?:mechanical|electrical|software|simulation|docs|tests|bom)/[\w./-]+\.\w+)"', text))
            found |= set(re.findall(r"(?<![\w./-])((?:[\w-]+/)+[\w.-]+\.md)\b", text))
        for path in sorted(found):
            if path.rstrip("/") not in there:
                missing.append(f"{where}: {path} is not in the repository")


def check_private() -> None:
    texts, others = private_rules()
    for path in OUT.rglob("*"):
        if not path.is_file():
            continue
        name = path.relative_to(OUT).as_posix()
        if texts.search(name):
            problems.append(f"private word in the file name {name}")
        text = read(path) if path.suffix in TEXT else path.read_bytes().decode("latin-1")
        if m := (texts if path.suffix in TEXT else others).search(text):
            problems.append(f"{name}: private word {m[0]!r}")


def build() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    for folder in FOLDERS:
        if (SITE / folder).is_dir():
            shutil.copytree(SITE / folder, OUT / folder, ignore=lambda _, names: [n for n in names if any(fnmatch.fnmatch(n, s) for s in SKIP)])
    film = OUT / "video/picking.mp4"
    if not film.exists() and STAND_IN_FILM.exists():
        film.parent.mkdir(exist_ok=True)
        shutil.copy2(STAND_IN_FILM, film)
        missing.append("dev/site/video/picking.mp4 does not exist yet, the film of the simulation stands in")
    values = numbers()
    for name in PAGES:
        if (SITE / name).exists():
            write(OUT / name, real_sizes(fill(read(SITE / name), {**values, "menu": menu(name), "footer": FOOTER}, name)))
        else:
            problems.append(f"{name} is missing")
    build_docs(read(OUT / "docs.html"))
    first = f"docs/{DOCS[0][1]}.html"
    text = read(OUT / first).replace('<link rel="canonical"', '<link data-x rel="canonical"')
    write(OUT / "docs.html", re.sub(r'(\b(?:href|src|srcset)=")(?!https?:|#|data:)(?:\.\./)?([^"]*)', lambda m: m[1] + (m[2] if m[0].find("../") >= 0 else "docs/" + m[2]), text).replace("<link data-x", "<link"))
    for report in REPORTS:
        if (REPO / report).exists():
            shutil.copy2(REPO / report, OUT / Path(report).name)
        else:
            missing.append(f"{report} does not exist yet")
    problems.extend(rules.style(SITE / "css") + rules.pages(OUT))
    add_versions()
    for page in OUT.rglob("*.html"):  # the server shows build.html at the address /build
        write(page, tight(re.sub(rf'("{re.escape(ADDRESS)}[\w/-]+)\.html"', r'\1"', read(page))))
    pages = ["", "build", "results"] + [f"docs/{n}" for _, n, _, _ in DOCS]
    write(OUT / "_headers", "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: SAMEORIGIN\n")
    write(OUT / "sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{ADDRESS}{p}</loc></url>\n" for p in pages) + "</urlset>\n")
    write(OUT / "robots.txt", f"User-agent: *\nAllow: /\nSitemap: {ADDRESS}sitemap.xml\n")
    check_links()
    check_github()
    check_private()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="fail when a picture, a film or a report is still missing")
    parser.add_argument("--serve", action="store_true", help="show the finished site in a browser")
    parser.add_argument("--port", type=int, default=8010)
    args = parser.parse_args()
    build()
    files = [p for p in OUT.rglob("*") if p.is_file()]
    size = sum(p.stat().st_size for p in files)
    big = max(files, key=lambda p: p.stat().st_size)
    print(f"Built {OUT.relative_to(REPO).as_posix()}: {len(files)} files, {size / 1e6:.1f} MB, largest {big.relative_to(OUT).as_posix()} with {big.stat().st_size / 1e6:.1f} MB")
    for title, found in (("Not there yet", missing), ("Wrong", problems)):
        if found:
            print(f"{title}:")
            print("\n".join(f"  {line}" for line in dict.fromkeys(found)))
    failed = bool(problems or (args.check and missing))
    print("The site is not ready." if failed else "The site is ready.")
    if args.serve:
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
        with http.server.ThreadingHTTPServer(("127.0.0.1", args.port), handler) as server:
            print(f"Open http://127.0.0.1:{args.port}/")
            server.serve_forever()
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
