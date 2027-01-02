"""Outlines for part scripts, in millimetres. Pure Python, shared by the Fusion and the local back end.

A closed loop is a list of segments: ('L', (u, v)) straight to the point, ('A', (um, vm), (u, v)) arc through a
mid point, ('S', [(u, v), ...]) smooth curve through points. The first entry is ('M', (u, v)). ('C', (u, v), r) is a circle,
('P', [(u, v), ...]) is one smooth closed curve through points (the first point is not repeated).
Planes: 'xz' (normal +Y), 'xy' (normal +Z), 'yz' (normal +X), ('tilt', deg) = 'xy' turned about X. (u, v) are the two world axes in that order.
('wall', deg) = upright plane through the Z axis point 0 that looks to the side `deg` (0 = +X, 90 = +Y): u runs to the right seen from outside, v = +Z.
"""
import math


# ---------------------------------------------------------------- 2D paths
def _unit(a, b):
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    return ((b[0] - a[0]) / d, (b[1] - a[1]) / d), d


def rounded(pts):
    """closed polygon with a radius per corner: [(u, v) or (u, v, r), ...] -> loop"""
    n, segs = len(pts), []
    for i in range(n):
        p = pts[i]
        r = p[2] if len(p) > 2 else 0
        a, b = pts[i - 1], pts[(i + 1) % n]
        if r <= 0:
            segs.append(('L', (p[0], p[1])))
            continue
        (ax, ay), la = _unit(p, a)
        (bx, by), lb = _unit(p, b)
        cosang = max(-1, min(1, ax * bx + ay * by))
        half = math.acos(cosang) / 2
        t = r / math.tan(half)
        if t > la + 1e-6 or t > lb + 1e-6:
            raise ValueError(f'corner {i} at {p[:2]} radius {r} needs {t:.2f}, has {la:.2f} / {lb:.2f}')
        s, e = (p[0] + ax * t, p[1] + ay * t), (p[0] + bx * t, p[1] + by * t)
        mx, my = ax + bx, ay + by
        m = math.hypot(mx, my)
        d = r / math.sin(half)
        c = (p[0] + mx / m * d, p[1] + my / m * d)
        mid = (c[0] - mx / m * r, c[1] - my / m * r)
        segs += [('L', s), ('A', mid, e)]
    last = segs[-1][-1]
    out = [('M', last)]
    cur = last
    for s in segs:
        end = s[-1]
        if s[0] == 'L' and math.hypot(end[0] - cur[0], end[1] - cur[1]) < 1e-6:
            continue
        out.append(s)
        cur = end
    return out


def rect(u0, v0, u1, v1, r=0):
    return rounded([(u0, v0, r), (u1, v0, r), (u1, v1, r), (u0, v1, r)])


def circle(u, v, r):
    return ('C', (u, v), r)


def smooth(pts):
    """one smooth closed curve through points, give them close together where the curve is tight"""
    return ('P', [(q[0], q[1]) for q in pts])


def slot(u0, v0, u1, v1, w):
    """round-ended slot between two centres"""
    (dx, dy), d = _unit((u0, v0), (u1, v1))
    nx, ny, h = -dy * w / 2, dx * w / 2, w / 2
    return [('M', (u0 + nx, v0 + ny)), ('A', (u0 - dx * h, v0 - dy * h), (u0 - nx, v0 - ny)), ('L', (u1 - nx, v1 - ny)),
            ('A', (u1 + dx * h, v1 + dy * h), (u1 + nx, v1 + ny)), ('L', (u0 + nx, v0 + ny))]


def hexagon(u, v, af, rot=0):
    r = af / math.sqrt(3)
    return rounded([(u + r * math.cos(math.radians(60 * k + rot)), v + r * math.sin(math.radians(60 * k + rot))) for k in range(6)])


def octagon(u, v, af):
    r = af / 2 / math.cos(math.pi / 8)
    return rounded([(u + r * math.cos(math.radians(45 * k + 22.5)), v + r * math.sin(math.radians(45 * k + 22.5))) for k in range(8)])


def move(loop, du=0, dv=0, rot=0, mir=False):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def f(q):
        x, y = (-q[0] if mir else q[0]), q[1]
        return (x * c - y * s + du, x * s + y * c + dv)
    if isinstance(loop, tuple):
        return ('P', [f(q) for q in loop[1]]) if loop[0] == 'P' else ('C', f(loop[1]), loop[2])
    out = []
    for g in loop:
        if g[0] == 'S':
            out.append(('S', [f(q) for q in g[1]]))
        else:
            out.append((g[0],) + tuple(f(q) for q in g[1:]))
    return out


def hull(items):
    """tight outline around circles and points: [(u, v, r), ...] with r = 0 for a sharp corner"""
    pts = []
    for i, (u, v, r) in enumerate(items):
        for k in range(360 if r else 1):
            t = math.radians(k)
            pts.append((round(u + r * math.cos(t), 7), round(v + r * math.sin(t), 7), i))
    pts.sort()
    cr = lambda o, a_, b_: (a_[0] - o[0]) * (b_[1] - o[1]) - (a_[1] - o[1]) * (b_[0] - o[0])

    def half(seq):
        h = []
        for q in seq:
            while len(h) > 1 and cr(h[-2], h[-1], q) <= 0:
                h.pop()
            h.append(q)
        return h[:-1]
    order = []
    for q in half(pts) + half(pts[::-1]):
        if not order or order[-1] != q[2]:
            order.append(q[2])
    if len(order) > 1 and order[0] == order[-1]:
        order.pop()
    n, norm = len(order), []
    for i in range(n):
        (u1, v1, r1), (u2, v2, r2) = items[order[i]], items[order[(i + 1) % n]]
        (ux, uy), d = _unit((u1, v1), (u2, v2))
        k = (r1 - r2) / d
        w = math.sqrt(1 - k * k)
        norm.append((ux * k + uy * w, uy * k - ux * w))
    loop = []
    for i in range(n):
        u, v, r = items[order[i]]
        n0, n1 = norm[i - 1], norm[i]
        p0, p1 = (u + r * n0[0], v + r * n0[1]), (u + r * n1[0], v + r * n1[1])
        if not loop:
            first = p1
            loop.append(('M', p1))
            tail = (p0, (u, v, r), n0, n1)
            continue
        loop.append(('L', p0))
        if r:
            t0, t1 = math.atan2(n0[1], n0[0]), math.atan2(n1[1], n1[0])
            tm = t0 + ((t1 - t0) % (2 * math.pi)) / 2
            loop.append(('A', (u + r * math.cos(tm), v + r * math.sin(tm)), p1))
    p0, (u, v, r), n0, n1 = tail
    loop.append(('L', p0))
    if r:
        t0, t1 = math.atan2(n0[1], n0[0]), math.atan2(n1[1], n1[0])
        tm = t0 + ((t1 - t0) % (2 * math.pi)) / 2
        loop.append(('A', (u + r * math.cos(tm), v + r * math.sin(tm)), first))
    return loop


def bridge_loops(u, v, r_pocket, r_hole, hexa=False):
    """two thin steps that let a hole start in the air above a pocket on the print bed: (strip, square)"""
    h = r_hole
    if hexa:                                            # pocket = hexagon(af = 2 r_pocket, rot = 30): flats at +-u
        c = r_pocket / math.cos(math.radians(30))
        e = c - h * math.tan(math.radians(30))
        strip = rounded([(u + h, v - e), (u + h, v + e), (u, v + c), (u - h, v + e), (u - h, v - e), (u, v - c)])
    else:
        e = math.sqrt(r_pocket ** 2 - h ** 2)
        strip = [('M', (u + h, v - e)), ('L', (u + h, v + e)), ('A', (u, v + r_pocket), (u - h, v + e)),
                 ('L', (u - h, v - e)), ('A', (u, v - r_pocket), (u + h, v - e))]
    return strip, rect(u - h, v - h, u + h, v + h)


def arc_points(a, m, b, n=24):
    """points along the arc a -> m -> b"""
    d = 2 * (a[0] * (m[1] - b[1]) + m[0] * (b[1] - a[1]) + b[0] * (a[1] - m[1]))
    if abs(d) < 1e-9:
        return [a, m, b]
    sq = [q[0] ** 2 + q[1] ** 2 for q in (a, m, b)]
    cx = (sq[0] * (m[1] - b[1]) + sq[1] * (b[1] - a[1]) + sq[2] * (a[1] - m[1])) / d
    cy = (sq[0] * (b[0] - m[0]) + sq[1] * (a[0] - b[0]) + sq[2] * (m[0] - a[0])) / d
    r = math.hypot(a[0] - cx, a[1] - cy)
    t0, tm, t1 = [math.atan2(q[1] - cy, q[0] - cx) for q in (a, m, b)]
    up = lambda x: (x - t0) % (2 * math.pi)
    span = up(t1) if up(tm) <= up(t1) else up(t1) - 2 * math.pi
    return [(cx + r * math.cos(t0 + span * k / n), cy + r * math.sin(t0 + span * k / n)) for k in range(n + 1)]


def points(loop, n=24):
    """polyline of a loop, for size checks and for the 2D clearance check"""
    if isinstance(loop, tuple):
        if loop[0] == 'P':
            return list(loop[1])
        (u, v), r = loop[1], loop[2]
        return [(u + r * math.cos(2 * math.pi * k / 72), v + r * math.sin(2 * math.pi * k / 72)) for k in range(72)]
    out, cur = [], loop[0][1]
    for g in loop[1:]:
        if g[0] == 'A':
            out += arc_points(cur, g[1], g[2], n)[1:]
        elif g[0] == 'S':
            out += list(g[1])
        else:
            out.append(g[1])
        cur = g[1][-1] if g[0] == 'S' else g[-1]
    return out


def _bbox(loop):
    q = points(loop)
    return (min(a[0] for a in q), min(a[1] for a in q), max(a[0] for a in q), max(a[1] for a in q))


def axes(axis):
    """unit vectors (u, v, normal) of a work plane: 'xy', 'xz', 'yz', ('tilt', deg) = 'xy' turned about the X axis or ('wall', deg) = upright, looks to the side deg"""
    if isinstance(axis, tuple):
        c, s_ = math.cos(math.radians(axis[1])), math.sin(math.radians(axis[1]))
        if axis[0] == 'wall':
            return (-s_, c, 0), (0, 0, 1), (c, s_, 0)
        return (1, 0, 0), (0, c, s_), (0, -s_, c)
    return {'xz': ((1, 0, 0), (0, 0, 1), (0, 1, 0)), 'xy': ((1, 0, 0), (0, 1, 0), (0, 0, 1)), 'yz': ((0, 1, 0), (0, 0, 1), (1, 0, 0))}[axis]


# ---------------------------------------------------------------- letters for the name on the shell
def _glyphs():
    """capital letters of height 1 with one stroke width: letter -> (width, outline, holes)"""
    t = 0.19
    w, r = 0.72, 0.36
    ring = rect(0, 0, w, 1, r - 1e-4)
    yt, yb = 0.74, 0.56                                                                         # end of the upper arc, top of the bar
    xo, xi_ = w / 2 + math.sqrt(r * r - (yt - 1 + r) ** 2), w / 2 + math.sqrt((r - t) ** 2 - (yt - 1 + r) ** 2)
    g = [('M', (w, yb)), ('L', (0.38, yb)), ('L', (0.38, yb - t)), ('L', (w - t, yb - t)), ('L', (w - t, r)), ('A', (w / 2, t), (t, r)), ('L', (t, 1 - r)),
         ('A', (w / 2, 1 - t), (xi_, yt)), ('L', (xo, yt)), ('A', (w / 2, 1), (0, 1 - r)), ('L', (0, r)), ('A', (w / 2, 0), (w, r)), ('L', (w, yb))]
    aw, ta, tl, y0 = 0.82, 0.115, 0.205, 0.18
    dx = aw / 2 - ta
    xi = lambda y: tl + dx * y
    a = rounded([(0, 0), (tl, 0), (xi(y0), y0), (aw - xi(y0), y0), (aw - tl, 0), (aw, 0), (aw / 2 + ta, 1), (aw / 2 - ta, 1)])
    ah = rounded([(xi(y0 + t), y0 + t), (aw - xi(y0 + t), y0 + t), (aw / 2, (aw / 2 - tl) / dx)])
    yb = 0.69 - math.sqrt(0.31 ** 2 - 0.05 ** 2)
    rr = [('M', (0, 0)), ('L', (t, 0)), ('L', (t, 0.38)), ('L', (0.45, 0)), ('L', (0.68, 0)), ('L', (0.42, yb)), ('A', (0.68, 0.69), (0.37, 1)), ('L', (0, 1)), ('L', (0, 0))]
    rh = [('M', (t, 0.56)), ('L', (0.37, 0.56)), ('A', (0.50, 0.69), (0.37, 0.82)), ('L', (t, 0.82)), ('L', (t, 0.56))]
    R, k, sw = (1 + t) / 4, (1 - 3 * t) / 4, 0.68                                               # S: two bowls, outer and inner radius
    a_, b_, ys = R, sw - R, yt - 1 + R                                                          # middle of the left and right bowls, end of the upper bowl above its middle
    on = lambda u, v, r_, deg: (u + r_ * math.cos(math.radians(deg)), v + r_ * math.sin(math.radians(deg)))
    eo, ei = math.degrees(math.asin(ys / R)), math.degrees(math.asin(ys / k))
    ss = [('M', on(b_, 1 - R, R, eo)), ('A', on(b_, 1 - R, R, (eo + 90) / 2), (b_, 1)), ('L', (a_, 1)), ('A', (0, 1 - R), (a_, 1 - 2 * R)), ('L', (b_, 1 - 2 * R)),
          ('A', (b_ + k, R), (b_, t)), ('L', (a_, t)), ('A', on(a_, R, k, 225 + ei / 2), on(a_, R, k, 180 + ei)), ('L', on(a_, R, R, 180 + eo)),
          ('A', on(a_, R, R, 225 + eo / 2), (a_, 0)), ('L', (b_, 0)), ('A', (sw, R), (b_, 2 * R)), ('L', (a_, 2 * R)), ('A', (a_ - k, 1 - R), (a_, 1 - t)), ('L', (b_, 1 - t)),
          ('A', on(b_, 1 - R, k, (ei + 90) / 2), on(b_, 1 - R, k, ei)), ('L', on(b_, 1 - R, R, eo))]
    return {'S': (sw, ss, []), 'O': (w, ring, [rect(t, t, w - t, 1 - t, r - t - 1e-4)]), 'L': (0.58, rounded([(0, 0), (0.58, 0), (0.58, t), (t, t), (t, 1), (0, 1)]), []), 'G': (w, g, []),
            'A': (aw, a, [ah]), 'R': (0.68, rr, [rh]), 'I': (t, rect(0, 0, t, 1), []),
            'N': (0.76, rounded([(0, 0), (t, 0), (t, 0.64), (0.54, 0), (0.76, 0), (0.76, 1), (0.76 - t, 1), (0.76 - t, 0.36), (0.22, 1), (0, 1)]), []),
            'K': (0.74, rounded([(0, 0), (t, 0), (t, 0.30), (0.30, 0.45), (0.50, 0), (0.74, 0), (0.43, 0.60), (0.72, 1), (0.47, 1), (t, 0.60), (t, 1), (0, 1)]), []), ' ': (0.35, None, [])}


def letters(word, size, u=0.0, v=0.0, gap=0.16, mir=False):
    """outlines of a word in capitals, centred at (u, v), `size` = height: (outlines, holes). Letters: O L G A R I N K S and space. mir = mirrored (see Part.word)"""
    gl = _glyphs()
    total = sum(gl[c][0] for c in word) + gap * (len(word) - 1)
    x, out, holes = -total / 2, [], []

    def f(loop, x):
        k = lambda q: ((-1 if mir else 1) * (q[0] + x) * size + u, (q[1] - 0.5) * size + v)
        return ('C', k(loop[1]), loop[2] * size) if isinstance(loop, tuple) else [(g[0],) + tuple(k(q) for q in g[1:]) for g in loop]
    for c in word:
        w, o, hs = gl[c]
        if o:
            out.append(f(o, x))
            holes += [f(h, x) for h in hs]
        x += w + gap
    return out, holes


DIRS = {'+x': (1, 0, 0), '-x': (-1, 0, 0), '+y': (0, 1, 0), '-y': (0, -1, 0), '+z': (0, 0, 1), '-z': (0, 0, -1)}


def direction(d):
    """'+x' ... '-z' or a vector -> unit vector"""
    d = DIRS.get(d, d)
    n = math.sqrt(sum(q * q for q in d))
    return tuple(q / n for q in d)


def across(d):
    """a unit vector at a right angle to d, the same one in both back ends"""
    e = (1, 0, 0) if abs(d[0]) < 0.9 else (0, 1, 0)
    k = sum(a * b for a, b in zip(d, e))
    return direction(tuple(b - k * a for a, b in zip(d, e)))


def hole_outline(d, depth, head=None, sink=0.1, cbore=None, angle=90.0, out=0.5):
    """half outline (radius, distance into the material) of a drilled hole; head = countersink diameter, cbore = (diameter, depth)"""
    r = d / 2
    if head:
        q = [(0, -out), (head / 2, -out), (head / 2, sink), (r, sink + (head / 2 - r) / math.tan(math.radians(angle / 2)))]
    elif cbore:
        q = [(0, -out), (cbore[0] / 2, -out), (cbore[0] / 2, cbore[1]), (r, cbore[1])]
    else:
        q = [(0, -out), (r, -out)]
    return rounded(q + [(r, depth), (0, depth)])
