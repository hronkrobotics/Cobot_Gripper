"""The rules for the look and the words of the website. build.py runs them, and a broken rule stops the build.

The pages are plain on purpose: one white column, a title, short text beside pictures and films. Colors, sizes and distances
have a name at the top of css/site.css, and only these names may be used. Every message says where, what, and how to correct it.
"""

from __future__ import annotations

import re
from pathlib import Path

NEVER = {
    "box-shadow": "A plain page has no shadows. Use a line: border: var(--thin) solid var(--line).",
    "text-shadow": "Take it out.",
    "filter": "Take it out.",
    "backdrop-filter": "Take it out.",
    "letter-spacing": "Take it out, the font is made for its own spacing.",
    "text-transform": "Write the words the way they should be read.",
    "animation": "Only films and the 3D view move on these pages. Take it out.",
    "transition": "Only films and the 3D view move on these pages. Take it out.",
}
COLOR = re.compile(r"#[0-9a-f]{3,8}\b|\b(?:rgba?|hsla?|oklch|color-mix)\(|(?<![\w-])(?:white|black|gr[ae]y|red|blue|green|orange)(?![\w-])", re.I)
SPACE = re.compile(r"(?:-?0|auto|2em|var\(--(?:near|gap|far|thin|size-text)\)|calc\((?:[^()]|var\([^()]*\))*\)|\s)+")
WORDS = {
    r"\bseamless|\beffortless|\bunleash|\bempower|\bsupercharg|\bgame.?chang|\bcutting.edge|\bstate.of.the.art|\bworld.class|\bnext.level|\brevolution(?:ary|iz)|\breimagin|\bstunning|\bleverag(?:es|ed|ing)\b|\bleverage (?:the|our|your)\b|\bgroundbreaking|\bboasts?\b|\bpeace of mind|\bsay goodbye|\blook no further": "It sounds like an advert. Say what the thing does, with a number if there is one.",
    r"\bdelv(?:es?|ing)\b|\bshowcas|\bunderscor(?:e[sd]?|ing)\b|\bintrica(?:te|cies)|\bcrucial|\bpivotal|\brealm\b|\bsurpass|\bgarner|\bemphasi[sz]ing|\bhighlighting\b|\badvancements?\b|\bresonates?\b|\bcomprehensive|\benhanc(?:e|es|ed|ing)\b|\bnotabl[ey]\b|\badditionally\b|\bfurthermore\b|\bmoreover\b|\btapestry|\btestament|\blandscape of\b|\binsights?\b|\bfoster|\bencompass|\bholistic|\bmeticulous|\bmyriad|\bplethora|\bsynerg|\bstreamlin": "Hardly anybody writes this word, text from a machine is full of it. Use the plain word, or take it out.",
    r"\bserves? as\b|\bstands? as an?\b|\bplays? an? [\w-]+ role\b|\bsetting the stage|\bmarks? a (?:shift|step)\b|\bin (?:summary|conclusion)\b|\bto summari[sz]e\b|\b(?:it is|it.s) (?:important|worth) (?:to note|noting)|\bdespite (?:these|its) (?:challenges|limits|limitations)|\bexperts (?:argue|agree|say)\b": "An empty phrase. Write is, or say the thing itself.",
    r"\bnot (?:yet )?built\b|\bnobody has (?:ever )?built|\bno hand has been built|\bnever been built|\bnothing (?:is|was|has been) built|\bbe the first to build": "The owner does not want these words. Say how far it is: CAD and design complete, initial prototyping underway.",
    r"\bnot just\b|\bisn.t just\b|\bmore than just\b|\bnot only\b": "Say what it is, not what it is not only.",
    "\u2014": "No long dashes. Make two sentences, or use a comma.",
    "[\u2600-\u26ff\u2728\U0001f300-\U0001faff]": "No emoji. Use a word.",
}


def style(css: Path) -> list[str]:
    """Colors, sizes and distances only by their names."""
    found, main = [], (css / "site.css").read_text(encoding="utf-8")
    names = re.findall(r"^  (--[\w-]+):", main, flags=re.M)
    said = lambda start: ", ".join(n for n in names if n.startswith(start))
    everything = ""
    for path in sorted(css.glob("*.css")):
        text = re.sub(r"/\*.*?\*/", lambda m: "\n" * m[0].count("\n"), path.read_text(encoding="utf-8"), flags=re.S)
        everything += text
        for number, line in enumerate(text.splitlines(), 1):
            if line.startswith(("  --", "@font-face", "  :root")):
                continue
            for name, value in re.findall(r"(?<![\w-])([a-z-]+)\s*:\s*([^;{}]+);", line):
                value, wrong = value.strip(), None
                if m := COLOR.search(value):
                    wrong = f"{name} uses the color {m[0]}", f"Use a color with a name: {said('--')}."
                elif name in NEVER:
                    wrong = name, NEVER[name]
                elif "gradient(" in value:
                    wrong = "a gradient", "Use one plain color, var(--white) or var(--pale)."
                elif name == "font-size" and not re.fullmatch(r"var\(--size-\w+\)|1em", value):
                    wrong = f"font-size {value}", f"Use one of {said('--size')}."
                elif name == "border-radius" and value not in ("0", "var(--round)", "100vw"):
                    wrong = f"border-radius {value}", "Use var(--round) for pictures, 100vw for the round buttons and dots, or 0."
                elif re.fullmatch(r"(?:padding|margin)(?:-\w+)?|(?:row-|column-)?gap", name) and not SPACE.fullmatch(value):
                    wrong = f"{name} {value}", "Use a distance with a name: var(--near), var(--gap) or var(--far)."
                elif name.startswith("border") and re.search(r"\d+px", value):
                    wrong = f"{name} {value}", "Use var(--thin) or var(--thick)."
                if wrong:
                    found.append(f"css/{path.name}:{number}: {wrong[0]}. {wrong[1]}")
    scripts = "".join(p.read_text(encoding="utf-8") for p in (css.parent / "js").glob("*.js"))
    found += [f"css/site.css: nothing uses {n}. Delete it." for n in names if f"var({n})" not in everything and f'"{n}"' not in scripts]

    def light(name: str) -> float:
        code = re.search(rf"^  {name}: #(\w{{6}});", main, flags=re.M)[1]
        parts = [int(code[i : i + 2], 16) / 255 for i in (0, 2, 4)]
        return sum(k * (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for k, c in zip((0.2126, 0.7152, 0.0722), parts))

    for front in ("--ink", "--text", "--link", "--good", "--careful", "--hand-link", "--hand-rail", "--hand-iris"):
        for back in ("--white", "--pale"):
            contrast = (light(back) + 0.05) / (light(front) + 0.05)
            if contrast < 4.5:
                found.append(f"css/site.css: {front} on {back} has a contrast of {contrast:.1f}. Make {front} darker until it reaches 4.5.")
    return found


def pages(out: Path) -> list[str]:
    """No class, picture or film without a use, one title for each page, and plain words."""
    found: list[str] = []
    text = {p: p.read_text(encoding="utf-8") for p in sorted(out.rglob("*.html"))}
    scripts = "".join(p.read_text(encoding="utf-8") for p in (out / "js").glob("*.js"))
    css = "".join(p.read_text(encoding="utf-8") for p in (out / "css").glob("*.css"))
    bare = re.sub(r"/\*.*?\*/|url\([^)]*\)", "", css, flags=re.S)
    styled = set(re.findall(r"\.([a-zA-Z][\w-]*)", re.sub(r"\{[^{}]*\}", "{}", bare)))
    used: set[str] = set()
    for path, page in text.items():
        where = path.relative_to(out).as_posix()
        classes = {c for m in re.findall(r'\bclass="([^"]*)"', page) for c in m.split()}
        used |= classes
        for name in sorted(classes - styled):
            if not re.search(rf"(?<![\w-]){re.escape(name)}(?![\w-])", scripts):
                found.append(f"{where}: neither a stylesheet nor a script knows the class {name}. Take it out, or use a class that exists.")
        if (n := len(re.findall(r"<h1\b", page))) != 1:
            found.append(f"{where}: {n} h1. Every page has one title.")
        for value in re.findall(r'\sstyle="([^"]*)"', page):
            if not re.fullmatch(r"--share:[\d.]+%|text-align: ?\w+;?", value):
                found.append(f'{where}: style="{value}". Styles belong into css/site.css, only the length of a bar (--share) is written in a page.')
        words = re.sub(r"<(script|style|code|pre)\b.*?</\1>|<!--.*?-->|<[^>]*>", " ", page, flags=re.S)
        for rule, fix in WORDS.items():
            for m in re.finditer(rule, words, flags=re.I):
                found.append(f'{where}: "{" ".join(words[max(0, m.start() - 30) : m.end() + 30].split())}". {fix}')
    for name in sorted(styled - used):                                # "g-" + hand in a script stands for g-link, g-rail, g-iris and g-same
        start = re.escape(name.rpartition("-")[0] + "-")
        if not re.search(rf"(?<![\w-])(?:{re.escape(name)}(?![\w-])|{start}(?:\$\{{|\" ?\+))", scripts):
            found.append(f"css: nothing uses .{name}. Delete the rule.")
    everything = "".join(text.values()) + scripts + css + "".join(p.read_text(encoding="utf-8") for p in (out / "data").glob("*.json"))
    for folder in ("img", "video", "fonts", "css", "js"):
        for path in sorted((out / folder).rglob("*")):
            stem = re.sub(r"(?<=_)(?:link|rail|iris)$", "", path.stem)      # the scripts put the name of the hand in
            if path.is_file() and path.name not in everything and not (stem != path.stem and f"{stem}${{" in scripts) and path.name != "OFL.txt":
                found.append(f"{folder}/{path.name}: no page uses it. Delete it.")
    return found
