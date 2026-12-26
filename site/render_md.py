"""Small Markdown to HTML converter for the docs of this repository. Standard library only.

It knows what our pages use: headings, lists, tables, code, quotes, links, pictures, <details> and <picture>.
HTML comments are dropped. A Mermaid flowchart becomes rows of boxes with arrows, so no script is needed.
"""

from __future__ import annotations

import html
import re
from dataclasses import dataclass, field
from typing import Callable

TAGS = r"br|details|summary|picture|source|img|p|div|sub|sup|kbd|b|i|em|strong|span"
HTML_BLOCK = re.compile(rf"^\s*</?(?:{TAGS})\b", re.I)
ITEM = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")
RULE = re.compile(r"^\s*(?:-{3,}|\*{3,}|_{3,})\s*$")
TABLE_LINE = re.compile(r"^\s*\|?\s*:?-+:?\s*(?:\|\s*:?-+:?\s*)*\|?\s*$")


@dataclass
class Page:
    html: str = ""
    title: str = ""
    headings: list[tuple[int, str, str]] = field(default_factory=list)  # level, anchor, text


def slug(text: str) -> str:
    """The anchor GitHub gives a heading."""
    return re.sub(r"[^\w\- ]", "", text.strip().lower()).replace(" ", "-")


def strip_comments(source: str) -> str:
    parts = re.split(r"(^```.*?^```[^\n]*$)", source, flags=re.S | re.M)
    return "".join(p if p.startswith("```") else re.sub(r"<!--.*?-->", "", p, flags=re.S) for p in parts)


class Renderer:
    def __init__(self, link: Callable[[str], str], picture: Callable[[str], tuple[str, str]]):
        self.link, self.picture = link, picture  # both turn an address of the .md file into one of the site

    # Text inside a line

    def inline(self, text: str) -> str:
        kept: list[str] = []

        def keep(value: str) -> str:
            kept.append(value)
            return f"\x00{len(kept) - 1}\x00"

        text = re.sub(r"(`+)(.+?)\1", lambda m: keep(f"<code>{html.escape(m[2].strip(), False)}</code>"), text)
        text = re.sub(r"\\([\\`*_{}\[\]()#+\-.!|<>~])", lambda m: keep(html.escape(m[1])), text)
        text = re.sub(rf"</?(?:{TAGS})\b[^>]*>", lambda m: keep(self.tag(m[0])), text, flags=re.I)
        text = re.sub(r"<(https?://[^>\s]+)>", lambda m: keep(self.anchor(m[1], html.escape(m[1]))), text)
        text = html.escape(text, False)
        text = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+&quot;.*?&quot;|\s+\".*?\")?\)", lambda m: keep(self.image(m[2], m[1])), text)
        text = re.sub(r"\[((?:[^\[\]]|\[[^\]]*\])+)\]\(((?:[^()\s]|\([^()]*\))+)\)", lambda m: keep(self.anchor(html.unescape(m[2]), self.marks(m[1]))), text)
        text = re.sub(r"(?<![\w\"/=>])https?://[^\s<)]+[^\s<).,;:]", lambda m: keep(self.anchor(html.unescape(m[0]), m[0])), text)
        text = self.marks(text)
        while "\x00" in text:
            text = re.sub(r"\x00(\d+)\x00", lambda m: kept[int(m[1])], text)
        return text

    @staticmethod
    def marks(text: str) -> str:
        text = re.sub(r"\*\*(?=\S)(.+?)(?<=\S)\*\*", r"<strong>\1</strong>", text)
        text = re.sub(r"(?<![\w*])\*(?=\S)([^*]+?)(?<=\S)\*(?![\w*])", r"<em>\1</em>", text)
        text = re.sub(r"(?<![\w_])_(?=\S)([^_]+?)(?<=\S)_(?![\w_])", r"<em>\1</em>", text)
        return re.sub(r"~~(.+?)~~", r"<del>\1</del>", text)

    def anchor(self, href: str, inner: str) -> str:
        href = self.link(href)
        out = ' target="_blank" rel="noreferrer"' if re.match(r"https?:", href) else ""
        return f'<a href="{html.escape(href)}"{out}>{inner}</a>'

    def image(self, src: str, alt: str) -> str:
        src, size = self.picture(html.unescape(src))
        return f'<img src="{html.escape(src)}" alt="{html.escape(html.unescape(alt))}"{size} loading="lazy" />'

    def tag(self, tag: str) -> str:
        def swap(m: re.Match) -> str:
            return f'{m[1]}="{html.escape(self.picture(html.unescape(m[2]))[0])}"'

        tag = re.sub(r'\b(srcset|src)="([^"]+)"', swap, tag)
        tag = re.sub(r"\son\w+=\"[^\"]*\"", "", tag)
        return tag.replace("<img ", '<img loading="lazy" ', 1)

    # Blocks

    def page(self, source: str) -> Page:
        self.out = Page()
        self.used: dict[str, int] = {}
        source = strip_comments(source.replace("\r\n", "\n")).replace("\t", "    ")
        self.out.html = self.blocks(source.split("\n"))
        return self.out

    def heading(self, level: int, text: str) -> str:
        inner = self.inline(text)
        plain = html.unescape(re.sub(r"<[^>]+>", "", inner))
        name = slug(plain)
        count = self.used.get(name, 0)
        self.used[name] = count + 1
        if count:
            name = f"{name}-{count}"
        if level == 1 and not self.out.title:
            self.out.title = plain
        elif level == 1:                    # a page has one top heading, GitHub texts sometimes have two
            level = 2
        self.out.headings.append((level, name, plain))
        more = f'<a class="anchor" href="#{name}" aria-label="Link to {html.escape(plain)}">#</a>' if level in (2, 3) else ""
        return f'<h{level} id="{name}">{inner}{more}</h{level}>'

    def blocks(self, lines: list[str], tight: bool = False) -> str:
        out: list[str] = []
        i, n = 0, len(lines)
        while i < n:
            line = lines[i]
            if not line.strip():
                i += 1
            elif m := re.match(r"^(\s{0,3})(```+|~~~+)\s*([\w-]*)", line):
                j = i + 1
                while j < n and not lines[j].strip().startswith(m[2]):
                    j += 1
                body = [re.sub(rf"^\s{{0,{len(m[1])}}}", "", x) for x in lines[i + 1 : j]]
                out.append(flowchart(body) if m[3] == "mermaid" else f"<pre><code>{html.escape(chr(10).join(body), False)}</code></pre>")
                i = j + 1
            elif m := re.match(r"^(#{1,6})\s+(.*?)\s*#*$", line):
                out.append(self.heading(len(m[1]), m[2]))
                i += 1
            elif RULE.match(line):
                out.append("<hr />")
                i += 1
            elif line.lstrip().startswith(">") and not line.startswith("    "):
                j = i
                while j < n and lines[j].strip() and (lines[j].lstrip().startswith(">") or j > i):
                    j += 1
                inner = [re.sub(r'^\s*> ?', '', x) for x in lines[i:j]]
                mark = re.fullmatch(r"\[!(WARNING|CAUTION|IMPORTANT|NOTE|TIP)\]\s*", inner[0])      # the colored boxes of GitHub
                if mark:
                    kind = "warning" if mark[1] in ("WARNING", "CAUTION") else "note"
                    out.append(f'<blockquote class="{kind}"><strong>{mark[1].capitalize()}</strong>{self.blocks(inner[1:])}</blockquote>')
                else:
                    out.append(f"<blockquote>{self.blocks(inner)}</blockquote>")
                i = j
            elif ITEM.match(line):
                block, i = self.list(lines, i)
                out.append(block)
            elif line.startswith("    "):
                j = i
                while j < n and (lines[j].startswith("    ") or (not lines[j].strip() and j + 1 < n and lines[j + 1].startswith("    "))):
                    j += 1
                out.append(f"<pre><code>{html.escape(chr(10).join(x[4:] for x in lines[i:j]), False)}</code></pre>")
                i = j
            elif "|" in line and i + 1 < n and "|" in lines[i + 1] and TABLE_LINE.match(lines[i + 1]):
                j = i + 2
                while j < n and lines[j].strip() and "|" in lines[j]:
                    j += 1
                out.append(self.table(lines[i], lines[i + 1], lines[i + 2 : j]))
                i = j
            elif HTML_BLOCK.match(line):
                out.append(self.inline(line.strip()))
                i += 1
            else:
                j = i + 1
                while j < n and lines[j].strip() and not self.stops(lines, j):
                    j += 1
                text = "\n".join(x.strip() + ("<br />" if x.endswith("  ") else "") for x in lines[i:j])
                out.append(self.inline(text) if tight else f"<p>{self.inline(text)}</p>")
                i = j
        return "\n".join(out)

    @staticmethod
    def stops(lines: list[str], j: int) -> bool:
        """Does line j end a paragraph?"""
        line = lines[j]
        if re.match(r"^\s{0,3}(#{1,6}\s|```|~~~|>)", line) or RULE.match(line) or re.match(r"^\s*</?(details|summary|picture|div|p)\b", line, re.I):
            return True
        m = ITEM.match(line)
        return bool(m and (not m[2][0].isdigit() or m[2][:-1] == "1"))

    def list(self, lines: list[str], i: int) -> tuple[str, int]:
        first = ITEM.match(lines[i])
        indent, ordered = len(first[1]), first[2][0].isdigit()
        items: list[list[str]] = []
        loose, n = False, len(lines)
        while i < n:
            m = ITEM.match(lines[i])
            if m and len(m[1]) <= indent + 1 and m[2][0].isdigit() == ordered:
                items.append([m[3]])
                body = len(m[1]) + len(m[2]) + 1
                i += 1
                while i < n:
                    line = lines[i]
                    deep = len(line) - len(line.lstrip())
                    if not line.strip():
                        k = i
                        while k < n and not lines[k].strip():
                            k += 1
                        if k < n and len(lines[k]) - len(lines[k].lstrip()) >= min(body, indent + 2):
                            items[-1] += [""] * (k - i)
                            loose = True
                            i = k
                            continue
                        break
                    if deep >= min(body, indent + 2):
                        items[-1].append(line[min(deep, body):])
                    elif ITEM.match(line) or self.stops(lines, i):
                        break
                    else:
                        items[-1].append(line.strip())
                    i += 1
                continue
            k = i
            while k < n and not lines[k].strip():
                k += 1
            m = ITEM.match(lines[k]) if k < n else None
            if k > i and m and len(m[1]) == indent and m[2][0].isdigit() == ordered:
                i = k
                continue
            break
        start = f' start="{int(first[2][:-1])}"' if ordered and first[2][:-1] != "1" else ""
        tag = "ol" if ordered else "ul"
        inner = "\n".join(self.item(item, not loose) for item in items)
        return f"<{tag}{start}>\n{inner}\n</{tag}>", i

    def item(self, lines: list[str], tight: bool) -> str:
        """One point of a list. "[ ]" at the start becomes a box to tick."""
        box = re.match(r"\[([ xX])\]\s+", lines[0])
        if not box:
            return f"<li>{self.blocks(lines, tight=tight)}</li>"
        body = self.blocks([lines[0][box.end():], *lines[1:]], tight=tight)
        return f'<li class="tick"><label><input type="checkbox"{" checked" if box[1] != " " else ""} /> <span>{body}</span></label></li>'

    def table(self, head: str, rule: str, rows: list[str]) -> str:
        def cells(line: str) -> list[str]:
            line = line.strip()
            line = line[1:] if line.startswith("|") else line
            line = line[:-1] if line.endswith("|") and not line.endswith("\\|") else line
            found = re.split(r"\|(?=(?:[^`]*`[^`]*`)*[^`]*$)", line.replace("\\|", "\x01"))
            return [c.replace("\x01", "|").strip() for c in found]

        align = [' style="text-align:right"' if c.endswith(":") and not c.startswith(":") else ' style="text-align:center"' if c.endswith(":") else "" for c in cells(rule)]
        top = cells(head)

        def row(line: str, tag: str) -> str:
            found = (cells(line) + [""] * len(align))[: len(align)]
            if tag == "td" and len(found) > 2 and found[0].startswith("**") and not any(found[1:]):     # a heading inside the table
                return f'<tr class="group"><td colspan="{len(align)}">{self.inline(found[0])}</td></tr>'
            return "<tr>" + "".join(f"<{tag}{a}>{self.inline(c)}</{tag}>" for c, a in zip(found, align)) + "</tr>"

        body = "\n".join(row(r, "td") for r in rows)
        return f"<table>{'<thead>' + row(head, 'th') + '</thead>' if any(top) else ''}<tbody>\n{body}\n</tbody></table>"


# Mermaid flowcharts as rows of boxes

NODE = re.compile(r"\s*(\w+)\s*(?:\[\"?(.*?)\"?\]|\(\"?(.*?)\"?\)|\{\"?(.*?)\"?\})?")
ARROW = re.compile(r"\s*(?:(<?)--\s*(?:\"([^\"]*)\"|([^-|>][^>]*?))\s*-->|(<?)-->\s*(?:\|([^|]*)\|)?)")


def flowchart(lines: list[str]) -> str:
    names: dict[str, str] = {}
    edges: list[tuple[str, str, str, bool]] = []
    for line in lines[1:]:
        m = NODE.match(line)
        if not line.strip() or not m:
            continue
        at, end = m[1], m.end()
        label = next((g for g in m.groups()[1:] if g), None)
        names.setdefault(at, at)
        if label:
            names[at] = label
        while a := ARROW.match(line, end):
            m = NODE.match(line, a.end())
            if not m:
                break
            label = next((g for g in m.groups()[1:] if g), None)
            names.setdefault(m[1], m[1])
            if label:
                names[m[1]] = label
            edges.append((at, m[1], (a[2] or a[3] or a[5] or "").strip(), bool(a[1] or a[4])))
            at, end = m[1], m.end()
    box = lambda key: f'<span class="flow-box">{re.sub(r"&lt;br ?/?&gt;", "<br />", html.escape(names[key], False))}</span>'
    left, rows = list(edges), []
    while left:
        targets = {e[1] for e in left}
        edge = next((e for e in left if e[0] not in targets), left[0])
        row, seen = [box(edge[0])], {edge[0]}
        while edge:
            left.remove(edge)
            arrow = "\u2194" if edge[3] else "\u2192"
            note = f"<small>{html.escape(edge[2], False)}</small>" if edge[2] else ""
            row.append(f'<span class="flow-arrow">{note}{arrow}</span>{box(edge[1])}')
            seen.add(edge[1])
            edge = next((e for e in left if e[0] == edge[1] and e[1] not in seen), None)
        rows.append(f'<div class="flow-row">{"".join(row)}</div>')
    return f'<div class="diagram">{"".join(rows)}</div>'
