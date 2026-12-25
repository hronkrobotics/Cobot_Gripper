"""Small reader and writer for KiCad s-expression files, plus fixed uuids and the KiCad stroke font."""
import re
import uuid
from functools import lru_cache

_NS = uuid.UUID("6f1d3c52-7a55-4c1e-9a53-0f5c0c6e4a10")


def uid(*key):
    """Same input, same uuid, so a rebuild gives the same files."""
    return Q(str(uuid.uuid5(_NS, "/".join(str(k) for k in key))))


class Q(str):
    """A string that is written with quotes."""


def num(v):
    s = "%.4f" % v
    s = s.rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def _atom(v):
    if isinstance(v, Q):
        return '"' + v.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, (int, float)):
        return num(v)
    return str(v)


def dump(node, depth=0):
    """KiCad layout: one tab per level, short plain lists on one line."""
    if not isinstance(node, (list, tuple)):
        return _atom(node)
    if all(not isinstance(c, (list, tuple)) for c in node):
        return "(" + " ".join(_atom(c) for c in node) + ")"
    if node[0] == "pts":
        return "(pts " + " ".join(dump(c) for c in node[1:]) + ")"
    out, i = [], 0
    while i < len(node) and not isinstance(node[i], (list, tuple)):
        out.append(_atom(node[i]))
        i += 1
    pad = "\n" + "\t" * (depth + 1)
    return "(" + " ".join(out) + "".join(pad + dump(c, depth + 1) for c in node[i:]) + "\n" + "\t" * depth + ")"


_TOK = re.compile(r'\s*(?:(\()|(\))|"((?:[^"\\]|\\.)*)"|([^\s()"]+))')


def parse(text):
    stack, cur, pos = [], [], 0
    text = text.rstrip()
    while pos < len(text):
        m = _TOK.match(text, pos)
        if not m:
            raise ValueError("bad s-expression at %d" % pos)
        pos = m.end()
        if m.group(1):
            stack.append(cur)
            cur = []
        elif m.group(2):
            if not stack:
                raise ValueError("extra closing bracket at %d" % pos)
            done, cur = cur, stack.pop()
            cur.append(done)
        elif m.group(3) is not None:
            cur.append(Q(m.group(3).replace("\\n", "\n").replace('\\"', '"').replace("\\\\", "\\")))
        else:
            cur.append(m.group(4))
    if stack:
        raise ValueError("missing closing bracket")
    if len(cur) != 1:
        raise ValueError("expected one top level list")
    return cur[0]


def find(node, tag):
    """First child list that starts with tag, or None."""
    for c in node:
        if isinstance(c, list) and c and c[0] == tag:
            return c
    return None


def findall(node, tag):
    return [c for c in node if isinstance(c, list) and c and c[0] == tag]


# --------------------------------------------------------------------------- stroke text
@lru_cache(None)
def _glyphs():
    from gerbonara.newstroke import Newstroke  # the font KiCad uses
    return Newstroke.load().glyphs


def text_width(s, size, wide=1.0):
    """wide < 1 = narrow letters of the same height"""
    g = _glyphs()
    return sum(0.6 if c == " " else g.get(c, g["?"])[0] for c in s) * size * wide


def text_strokes(s, x, y, size=1.0, rotation=0, align="center", mirror=False, wide=1.0):
    """Polylines (mm, y up) for one line of text. (x, y) is the middle of the capital letters.

    align: left / center / right, as read. mirror=True for text on the solder side, still in board coordinates.
    """
    import math
    g = _glyphs()
    w = text_width(s, size, wide)
    cx = {"left": 0.0, "center": -w / 2, "right": -w}[align]
    a = math.radians(rotation)
    ca, sa = math.cos(a), math.sin(a)
    out = []
    for c in s:
        if c == " ":
            cx += 0.6 * size * wide
            continue
        width, strokes = g.get(c, g["?"])
        for st in strokes:
            pts = []
            for px, py in st:
                u, v = cx + px * size * wide, (-py - 0.5476) * size
                if mirror:
                    u = -u
                pts.append((x + u * ca - v * sa, y + u * sa + v * ca))
            if len(pts) == 1:
                pts = pts * 2
            out.append(pts)
        cx += width * size * wide
    return out
