"""Does an arm gripper fit? Swings the arms, slides the crosshead, looks for collisions, draws it.

A JSON file with one arm design holds
  "geo":  parameters for arms.geo(), for example {"R": 84, "a": 42, "d": 23, "zp": 95.9, "t_pad": 23, "h": 81}
  "bar":  the crosshead linkage, for example {"r": 25, "L": 20, "g": null, "xf": null, "up": true}   (null or missing when there is none)
  "layout": list of solids in the gripper frame (origin at the centre of the robot flange face, +Z to the fingertips, X = opening, Y = depth), mm,
            all in the CLOSED position:
    {"n": "motor",         "g": "body",     "k": "bought",   "cyl": ["z", 0, 0, 26.5, 10, 54.2], "m": 262}
    {"n": "crosshead",     "g": "cross",    "k": "machined", "box": [-20, 20, -8, 8, 95, 115], "mat": "al"}
    {"n": "driver link R", "g": "driver",   "k": "machined", "beam": ["A", "C", 9, 10.9, -13, 13], "mat": "al", "fill": 0.6}
    {"n": "lever R",       "g": "driver",   "k": "machined", "beam": ["A", "E", 7, 8, -5, 5], "mat": "al"}
    {"n": "bar R",         "g": "bar",      "k": "machined", "beam": ["E", "F", 5, 8, 8, 13], "mat": "al"}
g      body      stands still
       cross     slides along Z with the carriage pin F
       driver    turns about pivot A        follower  turns about pivot B        finger  moves with pin C and stays upright
       bar       moves with pins E and F
       pose      any other moving part: give "pose": {"half": [dx, dz, turn_deg, cx, cz], "open": [...]} from the closed position
                 (first turned clockwise, + = toward +X, about (cx, cz), then moved)
       driver, follower, finger, bar and pose parts are for the RIGHT finger; the mirrored left twin is made automatically
       ("sym": "none" switches that off). body and cross parts can ask for a mirrored twin with "sym": "mirror".
k      bought | machined | printed | space (room kept free, checked like a part)
shapes box [x0, x1, y0, y1, z0, z1]      cyl [axis, a, b, r, lo, hi], (a, b) = centre in the other two axes in xyz order
       beam [p, q, half_width, eye_radius, y0, y1]: a bar in the XZ plane between two pins (names A B C D E F or [x, z]) with round eyes
       poly [[[x, z], ...], y0, y1]: any outline in the XZ plane
"hole": true cuts the shape out of the parts named in "of".   "touch": names it may overlap (fits, meshing teeth). Explain them in the notes.
mass   "m" in grams, or "mat" (al, steel, brass, petcf) with "fill" 0 to 1 of the solid volume

Run:  python docs/studies/scripts/fit_arm.py FILE.json     prints collisions at 9 openings (3 when a pose part is used), envelope, mass, and writes FILE.png beside it
pivots_calc.py and geometry.py use it as a module.
"""
import json
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.join(HERE, '../../../mechanical/design')             # common.py and arms.py, the shared formulas of the studies
sys.path[:0] = [HERE, os.path.join(DESIGN, 'drive_study'), os.path.join(DESIGN, 'arm_study')]
from shapely.affinity import rotate, translate, scale
from shapely.geometry import LineString, Point, Polygon, box as rect
from shapely.ops import unary_union
import arms

RHO = dict(al=2.70e-3, steel=7.85e-3, brass=8.5e-3, petcf=1.31e-3)
SLABS, EPS = 20, 0.05
MIRR = ('driver', 'follower', 'finger', 'bar', 'pose')


def points(g, b, th):
    A, B, C, D = arms.pins(g, th)
    P = dict(A=A, B=B, C=C, D=D)
    if b:
        P['E'], P['F'] = arms.crosshead(g, th, b)
        if P['F'] is None:
            raise SystemExit(f'the link bar cannot reach the carriage at link angle {th:.1f}')
    return P


def prisms(it, P):
    """a part as a list of (outline in XZ, y0, y1)"""
    pt = lambda q: P[q] if isinstance(q, str) else tuple(q)
    if 'box' in it:
        b = it['box']
        return [(rect(min(b[0], b[1]), min(b[4], b[5]), max(b[0], b[1]), max(b[4], b[5])), min(b[2], b[3]), max(b[2], b[3]))]
    if 'beam' in it:
        p, q, w, e, y0, y1 = it['beam']
        p, q = pt(p), pt(q)
        s = unary_union([LineString([p, q]).buffer(w, 32), Point(p).buffer(e, 48), Point(q).buffer(e, 48)])
        return [(s, min(y0, y1), max(y0, y1))]
    if 'poly' in it:
        o, y0, y1 = it['poly']
        return [(Polygon([pt(q) for q in o]).buffer(0), min(y0, y1), max(y0, y1))]
    ax, a, b, r, lo, hi = it['cyl']
    lo, hi = min(lo, hi), max(lo, hi)
    if ax == 'y':
        return [(Point(a, b).buffer(r, 64), lo, hi)]
    out = []
    for i in range(SLABS):
        u0, u1 = -r + 2 * r * i / SLABS, -r + 2 * r * (i + 1) / SLABS
        w = math.sqrt(max(r * r - ((u0 + u1) / 2) ** 2, 0))
        out.append((rect(a - w, lo, a + w, hi), b + u0, b + u1) if ax == 'z' else (rect(lo, b - w, hi, b + w), a + u0, a + u1))
    return out


def cut(ps, holes):
    for ho, h0, h1 in holes:
        n = []
        for s, y0, y1 in ps:
            a, b = max(y0, h0), min(y1, h1)
            if b - a <= 1e-9 or not s.intersects(ho):
                n.append((s, y0, y1))
                continue
            if a > y0: n.append((s, y0, a))
            if b < y1: n.append((s, b, y1))
            d = s.difference(ho)
            if not d.is_empty: n.append((d, a, b))
        ps = n
    return ps


def mover(it, P0, P1, state):
    """rigid motion of the part's group from closed to this pose"""
    g = it.get('g', 'body')
    if g == 'body':
        return lambda s: s
    if g == 'cross':
        d = P1['F'][1] - P0['F'][1]
        return lambda s: translate(s, 0, d)
    if g == 'finger':
        d = (P1['C'][0] - P0['C'][0], P1['C'][1] - P0['C'][1])
        return lambda s: translate(s, *d)
    if g == 'pose':
        if state == 'closed':
            return lambda s: s
        dx, dz, t, cx, cz = it['pose'][state]
        return lambda s: translate(rotate(s, -t, origin=(cx, cz)), dx, dz)
    a, b = dict(driver=('A', 'C'), follower=('B', 'D'), bar=('E', 'F'))[g]
    an = lambda P: math.degrees(math.atan2(P[b][1] - P[a][1], P[b][0] - P[a][0]))
    t, d = an(P1) - an(P0), (P1[a][0] - P0[a][0], P1[a][1] - P0[a][1])
    return lambda s: translate(rotate(s, t, origin=P0[a]), *d)


def twin_name(n):
    return n[:-2] + ' L' if n.endswith(' R') else n + ' (twin)'


def build(q):
    g = arms.geo(**q.get('geo', {}))
    b = q.get('bar')
    if b:
        b = dict(arms.FIRST_BAR, **b)
    P0 = points(g, b, g['th_c'])
    lay = [dict(it) for it in q['layout']]
    for it in lay:
        it.setdefault('g', 'body'); it.setdefault('k', 'printed')
    names = [it['n'] for it in lay]
    holes = {}
    for it in lay:
        if it.get('hole'):
            for n in it.get('of', []):
                holes.setdefault(n, []).extend(prisms(it, P0))
                if n not in names:
                    print('hole', it['n'], 'names an unknown part:', n)
    parts = []
    for it in lay:
        if it.get('hole'):
            continue
        ps = cut(prisms(it, P0), holes.get(it['n'], []))
        parts.append((it['n'], it, ps, False))
        if it.get('sym') == 'mirror' or (it['g'] in MIRR and it.get('sym') != 'none'):
            parts.append((twin_name(it['n']), it, ps, True))
    return g, b, P0, parts, sorted({n for n in names if names.count(n) > 1})


def pose(part, P0, P1, state):
    _, it, ps, tw = part
    m = mover(it, P0, P1, state)
    f = (lambda s: scale(m(s), -1, 1, origin=(0, 0))) if tw else m
    return [(f(s), y0, y1) for s, y0, y1 in ps]


def allowed(a, b):
    """touch lists use the names as written in the file; a twin may touch what its original may touch, on either side"""
    base = lambda p: p[1]['n']
    return base(b) in a[1].get('touch', []) or b[0] in a[1].get('touch', []) or base(a) in b[1].get('touch', []) or a[0] in b[1].get('touch', [])


def check(q):
    g, b, P0, parts, twice = build(q)
    exact = any(p[1]['g'] == 'pose' for p in parts)
    ops = (0, 70, 140) if exact else tuple(17.5 * i for i in range(9))
    label = {0: 'closed', 70: 'half', 140: 'open'}
    hits, near, env, posed = {}, {}, {}, {}
    for o in ops:
        P1 = points(g, b, arms.theta(g, o))
        S = [pose(p, P0, P1, label.get(o)) for p in parts]
        posed[o] = S
        real = [(s, y0, y1) for p, ps in zip(parts, S) if p[1]['k'] != 'space' for s, y0, y1 in ps]
        env[o] = [round(f(v), 1) for f, v in ((min, [s.bounds[0] for s, _, _ in real]), (max, [s.bounds[2] for s, _, _ in real]), (min, [y for _, y, _ in real]),
                                             (max, [y for _, _, y in real]), (min, [s.bounds[1] for s, _, _ in real]), (max, [s.bounds[3] for s, _, _ in real]))]
        for i, p in enumerate(parts):
            for j in range(i + 1, len(parts)):
                r = parts[j]
                if allowed(p, r) or (p[1]['g'] == r[1]['g'] == 'body' and o) or (p[1]['g'] == r[1]['g'] == 'cross' and o):
                    continue
                for s, y0, y1 in S[i]:
                    for t, z0, z1 in S[j]:
                        dy = min(y1, z1) - max(y0, z0)
                        if dy <= EPS:
                            continue
                        k = (p[0], r[0])
                        if s.intersects(t):
                            a = s.intersection(t)
                            w = 0 if a.is_empty else min(a.bounds[2] - a.bounds[0], a.bounds[3] - a.bounds[1])
                            if w > EPS and a.area > 0.02:
                                h = hits.setdefault(k, {})
                                h[o] = max(h.get(o, 0), round(min(w, dy), 2))
                        elif p[1]['g'] != r[1]['g'] or p[1]['g'] in MIRR:
                            d = s.distance(t)
                            if d < 1.0 and d < near.get(k, (9, 0))[0]:
                                near[k] = (round(d, 2), o)
    mass, unknown = 0.0, []
    for n, it, ps, _ in parts:
        if 'm' in it:
            mass += it['m']
        elif 'mat' in it:
            mass += sum(s.area * (y1 - y0) for s, y0, y1 in ps) * RHO[it['mat']] * it.get('fill', 1.0)
        elif it['k'] != 'space':
            unknown.append(n)
    return g, b, parts, posed, hits, near, env, mass, unknown, twice


def draw(q, parts, posed, path):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MP, Rectangle
    col = dict(bought='#7f8fa6', machined='#e1b12c', printed='#44bd32', space='#ffffff')
    fig, ax = plt.subplots(1, 4, figsize=(24, 9), gridspec_kw=dict(width_ratios=(1, 1.35, 0.6, 1)))
    for c, (o, view) in enumerate(((0, 'xz'), (140, 'xz'), (0, 'yz'), (0, 'xy'))):
        a = ax[c]
        for p, ps in zip(parts, posed[o]):
            kw = dict(facecolor=col[p[1]['k']], alpha=0.35 if p[1]['k'] != 'space' else 0.05, edgecolor='k', lw=0.7, ls='--' if p[1]['k'] == 'space' else '-')
            if view == 'xz':
                u = unary_union([s for s, _, _ in ps])
                for s in getattr(u, 'geoms', [u]):
                    if not s.is_empty:
                        a.add_patch(MP(list(s.exterior.coords), **kw))
                x, z = u.centroid.x, u.centroid.y
            else:
                b = [min(s.bounds[0] for s, _, _ in ps), max(s.bounds[2] for s, _, _ in ps), min(y for _, y, _ in ps), max(y for _, _, y in ps),
                     min(s.bounds[1] for s, _, _ in ps), max(s.bounds[3] for s, _, _ in ps)]
                r = (b[2], b[4], b[3] - b[2], b[5] - b[4]) if view == 'yz' else (b[0], b[2], b[1] - b[0], b[3] - b[2])
                a.add_patch(Rectangle(r[:2], r[2], r[3], **kw))
                x, z = r[0] + r[2] / 2, r[1] + r[3] / 2
            if c != 1:
                a.text(x, z, p[0], fontsize=5, ha='center', va='center')
        a.set_title(('closed, front', 'open, front', 'closed, side (Y, Z)', 'closed, top (X, Y)')[c], fontsize=9)
        a.set_aspect('equal'); a.autoscale_view(); a.grid(alpha=0.2)
    fig.suptitle(f"{q.get('id', '')} {q.get('name', '')}   blue = bought, yellow = machined, green = printed", fontsize=11)
    fig.tight_layout()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fig.savefig(path, dpi=72)
    plt.close(fig)


if __name__ == '__main__':
    arg = sys.argv[1]
    f = os.path.abspath(arg)
    q = json.load(open(f, encoding='utf8'))
    g, b, parts, posed, hits, near, env, mass, unknown, twice = check(q)
    print('arms:', arms.envelope(g))
    if b:
        print('crosshead, 100 N on both pads:', arms.crosshead_summary(g, b))
    print('collisions:', 'none' if not hits else '')
    for k, v in hits.items():
        print('  ', k[0], '<->', k[1], {o: d for o, d in v.items()})
    if near:
        print('moving parts closer than 1 mm:', '; '.join(f'{k[0]} / {k[1]} {v[0]} at {v[1]:g}' for k, v in sorted(near.items(), key=lambda t: t[1][0])[:12]))
    for o in (0, 70, 140):
        e = env[o]
        print(f'opening {o:3d}  X {e[0]} to {e[1]} ({e[1] - e[0]:.0f})  Y {e[2]} to {e[3]} ({e[3] - e[2]:.0f})  Z {e[4]} to {e[5]}')
    print('mass of the listed parts:', round(mass), 'g', ('; no mass given for ' + ', '.join(unknown)) if unknown else '')
    if twice:
        print('same name used twice:', twice)
    out = os.path.splitext(f)[0] + '.png'
    draw(q, parts, posed, out)
    print('drawing:', out)
    sys.exit(1 if hits else 0)
