"""Print check, slicing and plates for one gripper. Page with more words: PRINTING.md

    python printing.py rail                 everything: files, check, pictures, slicing, plates  -> mechanical/rail/print/
    python printing.py rail check           only turn, export, check and draw (no slicer)
    python printing.py rail check "Box Lid" only parts whose name fits (* and ? allowed)       -> mechanical/rail/print/some/
    options: out=folder  nozzle=0.6 (PET-CF only)  printers=4  swap=asagf:petcf

It reads the table of the gripper (asm.py) and changes nothing there. Nothing is needed in the table, but these optional fields
of a printed part in PARTS are used when they are there. Directions are 'x', '-y', ... or (x, y, z) in the frame the part is drawn in.
    up='-z'      this direction points up on the printer          load='x'     main pull in the part, should run along the layers
    nozzle=0.6   default 0.4                                      support=True  print with supports
    walls=4, fill=0.4   less than solid (fill is also used by asm.py for the mass)
    brim=0       width of the brim in mm, else the tool decides
    film=True    the slicer closes a hole in the ceiling of a pocket with one thin layer (push it through after printing), so the ceiling gets flat
Optional in table.py itself: TOGETHER = [('Part A', 'Part B')] puts these onto one plate (two equal parts turned by 90 degrees to each other),
ONE_PRINTER = ('Part A', 'Part B') gives their plates to the same printer, so that they shrink the same way.
Without up= the tool looks for words like "y = -13.5 on the bed" or "printed on its front face" (front = +Y) in the part script, then it tries all six sides and takes the best one.
"""
import fnmatch
import glob
import hashlib
import importlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import warnings
import zipfile

import numpy as np
import shapely
from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
warnings.filterwarnings('ignore', category=DeprecationWarning)         # vtk
from asm import Asm                                                    # noqa: E402

SETTINGS = os.path.join(os.path.dirname(HERE), 'print_settings')
CACHE = os.path.join(tempfile.gettempdir(), 'gripper_print_cache')
BED = 210.0                                        # largest part
PLATE = 214                                        # room for parts and brims, the 5M draws its cleaning line at the edge of its 220
ANGLE = 45.0                                       # steeper than this needs something below it
BRIDGE = 12.0                                      # longest bridge, cadkit/README.md
LEDGE = 1.6                                        # this much may hang free at a flat ceiling (4 lines)
RING = 2.5                                         # the same for the ring above a pocket, where a smaller hole goes on (M5 head to M5 hole is 2.3)
SLOPE = 3.0                                        # this much may hang out on a steep or round ceiling (holes across up to about 8 mm)
WALL = dict(petcf=1.6, asagf=1.6, tpu=0.84, peba=0.84)
STIFF = ('petcf', 'asagf')
FF, BB = 'C:/Program Files/Flashforge/Orca-Flashforge/', 'C:/Program Files/Bambu Studio/'
SLICER = {'AD5M': (FF + 'flash studio.exe', FF + 'resources/profiles/Flashforge', 'Flashforge Adventurer 5M {} Nozzle', (0, 0)),
          'A1': (BB + 'bambu-studio.exe', BB + 'resources/profiles/BBL', 'Bambu Lab A1 {} nozzle', (128, 128))}
FILAMENT = dict(petcf='Gripper PET-CF', asagf='Gripper ASA-GF', tpu='Gripper TPU 95A', peba='Gripper PEBA 90A')
MATNAME = dict(petcf='PET-CF', asagf='ASA-GF', tpu='TPU 95A', peba='PEBA 90A')
USD = 1 / 1.4339                                   # CAD to USD, the rate used in bom/


# ================================================================ direction
def vec(d):
    if not isinstance(d, str):
        v = np.array(d, float)
        return v / np.linalg.norm(v)
    m = re.fullmatch(r'\s*([+-]?)\s*([xyz])\s*', d.lower())
    if not m:
        raise SystemExit(f"direction {d!r} not understood, use 'x', '-y', 'z' or (x, y, z)")
    v = np.zeros(3)
    v['xyz'.index(m[2])] = -1 if m[1] == '-' else 1
    return v


def name_of(v):
    k = int(np.argmax(np.abs(v)))
    return ('-' if v[k] < 0 else '+') + 'xyz'[k] if abs(v[k]) > .999 else '(%.2f, %.2f, %.2f)' % tuple(v)


def turn(up):
    """rotation matrix that brings `up` to +Z; a long side of the part should then lie along X or Y"""
    up = np.asarray(up, float)
    x = np.array([1., 0, 0]) if abs(up[0]) < .9 else np.array([0, 1., 0])
    x = x - up * (x @ up)
    x /= np.linalg.norm(x)
    return np.array([x, np.cross(up, x), up])


def words(A, part):
    """what the part script says about printing: the text of the function, or the line of the module header that names the part"""
    d = A.T.PARTS[part]
    if 'make' not in d:
        return ''
    m, fn = d['make'].split('.')
    import cadkit_local                                                # noqa: F401
    M = importlib.import_module(m)
    f = getattr(M, fn)
    out = f.__doc__ or ''
    if not out:                                                        # lip_right() only calls _lip(), and the text is there
        out = '\n'.join(getattr(getattr(M, q, None), '__doc__', None) or '' for q in f.__code__.co_names if q.startswith('_'))
    for line in (M.__doc__ or '').splitlines():
        q = re.split(r'\s{2,}|: ', line.strip())
        if len(q) > 1 and any(part.lower().startswith(n.strip().lower()) for n in q[0].split(',') if n.strip()):
            out += '\n' + line.strip()
    return out


def up_from_words(text, v):
    """'y = -13.5 on the bed' or 'rear face (w = 45.2)': the side of the part at that position lies on the bed. u, v, w are x, y, z"""
    for m in re.finditer(r'\b([xyzuvw])\s*=\s*([+-]?\d+(?:\.\d+)?)', text):
        near = text[max(0, m.start() - 60):m.end() + 40].lower()
        if ' bed' not in near and 'print' not in near:
            continue
        k, c = 'xyzuvw'.index(m[1]) % 3, float(m[2])
        lo, hi = v[:, k].min(), v[:, k].max()
        for side, s in ((lo, 1), (hi, -1)):
            if abs(side - c) < .06:
                e = np.zeros(3)
                e[k] = s
                return e
    m = re.search(r'print\w* (?:with |on |lying on )?(?:the |its )?(?:flat |big )?(front|rear) (?:face|wall|side)', text.lower())
    if m:                                                              # front is +Y, rear is -Y, like everywhere in the grippers
        return np.array([0., -1, 0] if m[1] == 'front' else [0., 1, 0])
    return None


# ================================================================ geometry of one part, already turned, lowest point at z = 0
class Body:
    def __init__(self, v, t):
        lo, hi = v.min(0), v.max(0)
        self.v = v - np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])
        self.t = t
        self.size = hi - lo
        self.man = Asm.closed(self.v, t)
        a, b, c = (self.v[t[:, i]] for i in range(3))
        n = np.cross(b - a, c - a)
        self.area = np.linalg.norm(n, axis=1) / 2
        self.n = n / np.maximum(2 * self.area, 1e-12)[:, None]
        z = self.v[t][:, :, 2]
        self.z0, self.z1 = z.min(1), z.max(1)
        self._s = {}

    def slice(self, z):
        k = round(z, 3)
        if k not in self._s:
            if self.man is not None:
                self._s[k] = rings(self.man.slice(k).to_polygons())
            else:                                                      # mesh with gaps: join the cut lines to rings
                import trimesh
                q = trimesh.intersections.mesh_plane(trimesh.Trimesh(self.v, self.t, process=False), (0, 0, 1), (0, 0, k + 1e-5))
                q = shapely.linestrings(np.round(q[:, :, :2], 4)) if len(q) else []
                self._s[k] = rings([p.exterior.coords for p in shapely.get_parts(shapely.polygonize(q))]) if len(q) else Polygon()
        return self._s[k]

    def solid(self, z):
        """the outline without slivers under 0.2 mm, no printer makes them and nothing can rest on them"""
        return self.slice(z).buffer(-.1, join_style=2).buffer(.1, join_style=2)

    def shadow(self):
        return rings(self.man.project().to_polygons()) if self.man else unary_union([Polygon(q) for q in self.v[self.t][:, :, :2] if Polygon(q).area > 1e-6])

    def steep(self):
        return (self.n[:, 2] < -math.sin(math.radians(ANGLE + 2))) & (self.z0 > .05) & (self.area > 1e-6)


def rings(polys):
    out = Polygon()
    p = [Polygon(q).buffer(0) for q in polys if len(q) > 2]
    for q in sorted((q for q in p if q.area > 1e-4), key=lambda q: -q.area):
        out = out.symmetric_difference(q)
    return out


def parts_of(g):
    return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and not q.is_empty]


def box_of(g):
    """long and short side of the tightest box around an outline"""
    r = g.minimum_rotated_rectangle
    if r.geom_type != 'Polygon':
        return (0.0, 0.0)
    c = np.array(r.exterior.coords)
    a, b = np.linalg.norm(c[1] - c[0]), np.linalg.norm(c[2] - c[1])
    return (max(a, b), min(a, b))


def bridge(new, prev, grow):
    """new = what is new in this layer outside of the layer below (prev) and its rim of width grow.
    The slicer lays bridge lines in the direction that is held best. (longest line held on both ends, free area, how far it hangs out)"""
    held = prev.buffer(grow + .1)
    shapely.prepare(held)
    root = prev.intersection(new.buffer(grow + .1))                    # where it really hangs on, a wall across a slot does not count
    c = new.centroid
    r = new.minimum_rotated_rectangle
    base = 0.0
    if r.geom_type == 'Polygon':
        q = np.array(r.exterior.coords)
        base = math.degrees(math.atan2(*(q[1] - q[0])[::-1]))
    best = None
    for a in sorted({round((base + k) % 180, 1) for k in (0, 90)} | {15.0 * k for k in range(12)}):
        g = affinity.rotate(new, -a, origin=c)
        x0, y0, x1, y1 = g.bounds
        step = max(.3, (y1 - y0) / 60)
        ys = np.arange(y0 + step / 2, y1, step)
        L = shapely.linestrings([[(x0 - 1, y), (x1 + 1, y)] for y in ys]) if len(ys) else []
        s = [q for q in shapely.get_parts(shapely.intersection(L, g)) if q.length > .05] if len(ys) else []
        if not s:
            continue
        co = np.array([q.coords[:][:1] + q.coords[:][-1:] for q in s])
        ln = np.abs(co[:, 1, 0] - co[:, 0, 0])
        ang = math.radians(a)
        d = co - np.array([c.x, c.y])
        w = np.stack([d[..., 0] * math.cos(ang) - d[..., 1] * math.sin(ang) + c.x, d[..., 0] * math.sin(ang) + d[..., 1] * math.cos(ang) + c.y], -1)
        ok = shapely.contains_xy(held, w[..., 0], w[..., 1])
        both = ok.all(1)
        free = float(ln[~both].sum() * step)
        span = float(ln[both].max()) + 2 * grow if both.any() else 0.0
        reach = 0.0
        if (~both).any():
            q = w[~both]
            pts = np.concatenate([q[:, 0], q[:, 1], q.mean(1)])
            reach = float(shapely.distance(prev if root.is_empty else root, shapely.points(pts)).max())
        cost = (round(free if reach > LEDGE else 0, 1) + max(0, span - BRIDGE) * 5, span)
        if best is None or cost < best[0]:
            best = (cost, span, free, reach)
    return best[1:] if best else (0.0, 0.0, 0.0)


def analyse(B, mat='petcf', h=0.2, quick=False):
    """everything about printability that the shape alone can tell. quick = only the 30 worst layers, to compare directions"""
    r = dict(size=B.size.round(1).tolist(), problems=[], marks=[], bridges=[], notes=[])
    say = lambda kind, text: r['problems'].append((kind, text))
    flex = mat not in STIFF
    fits = [a for a in range(0, 90, 5) if (lambda q: q[2] - q[0] <= BED and q[3] - q[1] <= BED)(affinity.rotate(B.shadow().envelope if a == 0 else B.shadow(), a).bounds)]
    r['angles'] = fits
    if not fits or B.size[2] > BED:
        say('size', f'{B.size[0]:.0f} x {B.size[1]:.0f} x {B.size[2]:.0f} does not fit into {BED:.0f} x {BED:.0f} x {BED:.0f}')
    elif 0 not in fits:
        r['notes'].append(f'fits only turned by {fits[0]} degrees')
    st = B.steep()
    r['steep_area'] = float(B.area[st].sum())
    r['bed_area'] = float(B.area[(B.n[:, 2] < -.999) & (B.z1 < .02)].sum())
    if B.man is None:
        say('mesh', 'the solid has gaps, repair it in the part script (asm.py part prints valid False). The numbers here are less sure')

    # ---- first layer
    first = B.slice(h / 2)
    feet = parts_of(first)
    feet = [q for q in feet if not any(p is not q and Polygon(p.exterior).contains(q) for p in feet)]          # not the inside of letters
    r['first_area'] = first.area
    r['feet'] = len(feet)
    hull = first.convex_hull
    L, W = box_of(hull)
    r['first_box'] = (round(L, 1), round(W, 1))
    small = [q for q in feet if q.area < 20 or box_of(q)[1] < 2]
    if small:
        a = min(small, key=lambda q: q.area)
        say('feet', f'{len(small)} small foot, {a.area:.0f} mm2, {box_of(a)[1]:.1f} wide' if len(small) == 1 else f'{len(small)} small feet, the smallest {a.area:.0f} mm2, {box_of(a)[1]:.1f} wide')
    r['tall'] = B.size[2] / max(W, .1)
    if r['tall'] > (3 if flex else 5):
        say('tall', f'{r["tall"]:.1f} times higher than its foot is wide, may be knocked over')
    k = 1.4 if mat == 'asagf' else 1.0
    r['warp'] = 'none' if flex else 'high' if L * k >= 140 or (L * k >= 90 and L / max(W, .1) >= 4) else 'some' if L * k >= 80 or (L * k >= 50 and L / max(W, .1) >= 4) else 'low'
    if r['warp'] == 'high':
        say('warp', f'long first layer ({L:.0f} x {W:.0f}), corners may lift: brim, clean plate, covered printer')
    r['brim'] = 0 if fits and r['warp'] in ('none', 'low') and r['tall'] < 3 and not small else 5

    # ---- layer by layer, only where faces are steep
    todo = {}
    for a, b, q in zip(B.z0[st].round(3), B.z1[st].round(3), (B.area * -B.n[:, 2])[st]):
        ks = range(max(1, math.floor(a / h - .5)), math.floor(b / h - .5) + 2)
        for k in ks:
            todo[k] = todo.get(k, 0) + q / len(ks)
    low = B.v[:, 2].copy()                                             # edges and points where something new begins, also when its faces are 45 degrees or vertical
    for i in range(3):
        np.minimum.at(low, B.t[:, i], B.z0)
    for a in np.unique(B.v[(low > B.v[:, 2] - 1e-4) & (B.v[:, 2] > .05), 2].round(2)):
        k = max(1, math.floor(a / h - .5) + 1)
        todo[k] = todo.get(k, 0) + 5
        for q in (1, 2, 3):                                            # a sharp edge needs some layers before it is wide enough to be printed
            todo.setdefault(k + q, 0)
    if quick:
        todo = sorted(todo, key=lambda k: -todo[k])[:30]
    acc = {}
    top = math.ceil(B.size[2] / h - .5)
    for n in sorted(todo):
        if n >= top:
            continue
        zc, zp = (n + .5) * h, (n - .5) * h
        cur, prev = B.solid(zc), B.solid(zp)
        grow = h * math.tan(math.radians(ANGLE)) + .06
        held = prev.buffer(grow)
        for new in parts_of(cur.difference(held)):
            if new.area < .4:
                continue
            whole = [q for q in parts_of(cur) if q.intersects(new)]
            if not any(q.intersects(prev) for q in whole):
                acc.setdefault('air' if new.area > 2 else 'edge', []).append((new.area, zc, math.sqrt(new.area), new))
                continue
            span, free, reach = bridge(new, prev, grow)
            if span > 2:
                r['bridges'].append((round(span, 1), round(zc, 1)))
            if free > 1 and reach > LEDGE:
                rim = any(Polygon(i).area > .5 and not Polygon(i).buffer(-.05).intersects(prev) and Polygon(i).distance(new) < .05 for q in whole for i in q.interiors)
                acc.setdefault('strip' if reach > 5 and new.area < reach else 'hole' if rim and reach < RING else 'ledge' if free > 10 or reach > 4 else 'edge', []).append((free, zc, reach, new))
            if span > BRIDGE:
                acc.setdefault('bridge', []).append((new.area, zc, span, new))
            elif span > 2 and not (free > 1 and reach > LEDGE):
                r['marks'].append(('ok', new, zc, zc))
    for kind, text in (('air', 'starts in the air with nothing below'), ('strip', 'thin edge begins in the air, held at one end only, the slicer puts no support there: change the shape. Length'), ('hole', 'hole starts in the air'), ('ledge', 'flat ledge hangs free'), ('edge', 'small ledge hangs free'), ('bridge', 'bridge too long')):
        q = acc.get(kind)
        if not q:
            continue
        zs = sorted({round(c[1], 1) for c in q})
        tail = f' {max(c[2] for c in q):.1f} mm' if kind != 'air' else ''
        say(kind, f'{text}{tail}, {sum(c[0] for c in q):.0f} mm2 at height {zs[0]}' + (f' to {zs[-1]}' if len(zs) > 1 else ''))
        r['marks'] += [('bad', c[3], c[1], c[1]) for c in q]
        r['free'] = r.get('free', 0) + sum(c[0] for c in q)
    # ---- long slopes: every patch of steep faces, how far it leans out over what is below its lowest edge
    lean = []
    for f in patches(B, st & (B.n[:, 2] > -.985)):                     # flat ceilings are bridges and ledges, see above
        zlo, zhi = B.z0[f].min(), B.z1[f].max()
        if zhi - zlo < 2 * h:
            continue
        foot = unary_union([Polygon(q).buffer(.01) for q in B.v[B.t[f]][:, :, :2] if Polygon(q).area > 1e-5])
        below = B.slice(max(zlo, .04)).buffer(.05)
        if foot.is_empty:
            continue
        P = shapely.points(np.vstack([np.array(q.exterior.segmentize(1.0).coords) for q in parts_of(foot)]))
        reach = 99.0 if below.is_empty else float(shapely.distance(below, P).max())
        if reach > SLOPE:
            lean.append((reach, float(B.area[f].sum()), zlo, zhi))
            r['marks'].append(('bad', foot, zlo, zhi))
    if lean:
        q = max(lean)
        r['free'] = r.get('free', 0) + sum(c[1] for c in lean)
        say('slope', f'{len(lean)} slope{"s" * (len(lean) > 1)} flatter than 45 degrees, {sum(c[1] for c in lean):.0f} mm2, leaning out up to {q[0]:.1f} mm at height {q[2]:.1f} to {q[3]:.1f}')

    if quick:
        return r
    # ---- thin walls, in the plane of the layers
    lim = WALL[mat]
    thin = []
    zs = np.unique(np.round(np.concatenate([np.linspace(h / 2 + .6, B.size[2] - .05, 40), np.unique(B.z1.round(2))[:60] - .1]), 2)) if B.size[2] > 1 else np.array([B.size[2] / 2])
    for z in zs[(zs > 0) & (zs < B.size[2])]:
        s = B.slice(float(z))
        for q in parts_of(s.difference(s.buffer(-lim / 2 + .02).buffer(lim / 2 + .03, join_style=2, mitre_limit=1.5))):
            if q.area < .8:
                continue
            w = 2 * shapely.maximum_inscribed_circle(q, tolerance=.05).length
            if w > .1 and q.area / w > 3:
                thin.append((w, float(z), q.area / w, q))
    seen = {}
    for q in sorted(thin, key=lambda c: c[1]):                         # same place in the next layers = one wall
        g = seen.setdefault((round(q[3].centroid.x / 4), round(q[3].centroid.y / 4)), [])
        if g and q[1] - g[-1][-1][1] < max(1.5, B.size[2] / 20):
            g[-1].append(q)
        else:
            g.append([q])
    thin = []
    for g in (g for q in seen.values() for g in q):
        high, wide = g[-1][1] - g[0][1], max(c[0] for c in g) - min(c[0] for c in g)
        if high >= .5 and wide < .4 * high:                            # else it is engraved text or an edge that runs out sharp, both print well
            thin.append(max(g, key=lambda c: c[2]) + (g[0][1], g[-1][1]))
    if thin:
        q = min(thin, key=lambda c: c[0])
        say('thin', f'wall {q[0]:.2f} mm thin ({q[2]:.0f} mm long, height {q[4]:.1f} to {q[5]:.1f})' + (f' and {len(thin) - 1} more places' if len(thin) > 1 else '') + f', limit {lim}')
        r['marks'] += [('thin', c[3], c[4], c[5]) for c in thin]
    # ---- thin floors and roofs
    flat = {}
    for s in (1, -1):
        for i in np.where(s * B.n[:, 2] > .9999)[0]:
            flat.setdefault((round(float(B.z0[i]), 2), s), []).append(i)
    tops, bots = sorted(z for z, s in flat if s > 0), sorted(z for z, s in flat if s < 0)
    shape = lambda k: unary_union([Polygon(q).buffer(.005) for q in B.v[B.t[flat[k]]][:, :, :2] if Polygon(q).area > 1e-5])
    for a in bots:
        for b in tops:
            if .05 < b - a < .75:
                q = shape((a, -1)).intersection(shape((b, 1))).buffer(-.3).buffer(.3)
                if q.area > 6 and B.slice((a + b) / 2).buffer(.05).contains(q.buffer(-.3)):
                    say('floor', f'floor or roof only {b - a:.2f} mm thick, {q.area:.0f} mm2 at height {a:.1f}')
                    r['marks'].append(('thin', q, a, b))
    return r


def patches(B, st):
    """groups of steep faces that touch each other"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    f = np.where(st)[0]
    if not len(f):
        return []
    t = B.t[f]
    n = len(B.v)
    g = coo_matrix((np.ones(2 * len(t)), (np.r_[t[:, 0], t[:, 0]], np.r_[t[:, 1], t[:, 2]])), shape=(n, n))
    lab = connected_components(g, directed=False)[1][t[:, 0]]
    return [f[lab == k] for k in np.unique(lab)]


WEIGHT = dict(size=1000, mesh=0, air=60, strip=40, hole=12, ledge=30, edge=6, bridge=30, slope=30, thin=0, floor=0, warp=5, feet=15, tall=25)


def score(B, r):
    """how bad a direction is: problems first, then little contact with the bed, then height"""
    s = sum(WEIGHT[k] for k, _ in r['problems'])
    return s + .05 * min(4000, r.get('free', 0)) + 25 * (r['steep_area'] / B.area.sum()) - 25 * r['bed_area'] / B.area.sum() + 8 * B.size[2] / max(B.size)


def direction(A, part, mat, h):
    """(up, body, analysis, where the direction came from)"""
    d = A.T.PARTS[part]
    v, t = A.mesh(part)
    text = words(A, part)
    up, how = None, ''
    if d.get('up') is not None:
        up, how = vec(d['up']), 'table'
    else:
        up = up_from_words(text, v)
        how = 'script'
    if up is not None:
        B = Body(v @ turn(up).T, t)
        return up, B, analyse(B, mat, h), how, text
    c = []
    for q in ('z', '-z', 'x', '-x', 'y', '-y'):
        e = vec(q)
        B = Body(v @ turn(e).T, t)
        quick = 25 * B.area[B.steep()].sum() / B.area.sum() - 25 * B.area[(B.n[:, 2] < -.999) & (B.z1 < .02)].sum() / B.area.sum() + 8 * B.size[2] / max(B.size)
        c.append((quick, q, e, B))
    c.sort(key=lambda q: q[0])
    full = []
    for _, q, e, B in c[:4]:
        r = analyse(B, mat, h, True)
        full.append((score(B, r), q, e, B, r))
        if not [k for k, _ in r['problems'] if WEIGHT[k]]:
            break
    s, q, e, B, r = min(full, key=lambda q: q[0])
    return e, B, analyse(B, mat, h), 'guess', text


# ================================================================ files
def write_stl(path, v, t):
    a = np.zeros(len(t), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
    a['v'] = v[t]
    n = np.cross(a['v'][:, 1] - a['v'][:, 0], a['v'][:, 2] - a['v'][:, 0])
    a['n'] = n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    with open(path, 'wb') as f:
        f.write(b'gripper part, mm'.ljust(80) + np.uint32(len(t)).tobytes() + a.tobytes())


def write_3mf(path, name, v, t):
    from xml.sax.saxutils import quoteattr
    x = ['<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
         f'<resources><object id="1" type="model" name={quoteattr(name)}><mesh><vertices>']
    x += ['<vertex x="%.4f" y="%.4f" z="%.4f"/>' % tuple(q) for q in v]
    x += ['</vertices><triangles>'] + ['<triangle v1="%d" v2="%d" v3="%d"/>' % tuple(q) for q in t]
    x += ['</triangles></mesh></object></resources><build><item objectid="1"/></build></model>']
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels', '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model', ''.join(x))


# ================================================================ pictures
def picture(path, title, B, r, bad):
    """left: from above on the bed, middle and right: from below, bed taken away. red = problem, orange = thin, blue = bridge that should work.
    Pale red or pale orange = the place is hidden behind other faces"""
    import trimesh
    import vtk
    from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
    v, t = B.v, B.t
    col = np.full((len(t), 3), (176, 181, 188), np.uint8)
    if r['marks']:
        size = 1.5 if len(t) < 60000 else 4.0
        v, t = trimesh.remesh.subdivide_to_size(v, t, size, max_iter=12)
        c = v[t].mean(1)
        n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
        n = n[:, 2] / np.maximum(np.linalg.norm(n, axis=1), 1e-12)
        col = np.full((len(t), 3), (176, 181, 188), np.uint8)
        for kind, rgb in (('ok', (90, 150, 220)), ('thin', (245, 160, 40)), ('bad', (215, 35, 35))):
            for k, g, a, b in r['marks']:
                if k != kind:
                    continue
                m = (c[:, 2] > a - .35) & (c[:, 2] < b + .35) & ((n < -.68) if kind != 'thin' else True)
                i = np.where(m)[0]
                if len(i):
                    g = g.buffer(.35)
                    col[i[shapely.contains_xy(g, c[i, 0], c[i, 1])]] = rgb

    def actor(v, t, col=None, line=None):
        p = vtk.vtkPolyData()
        q = vtk.vtkPoints(); q.SetData(numpy_to_vtk(np.asarray(v, np.float32), deep=1)); p.SetPoints(q)
        ce = vtk.vtkCellArray(); k = np.shape(t)[1]
        ce.SetCells(len(t), numpy_to_vtkIdTypeArray(np.hstack([np.full((len(t), 1), k), t]).astype(np.int64).ravel(), deep=1))
        (p.SetLines if line else p.SetPolys)(ce)
        if col is not None:
            a = numpy_to_vtk(col, deep=1); a.SetName('c'); p.GetCellData().SetScalars(a)
        mp = vtk.vtkPolyDataMapper(); mp.SetInputData(p)
        ac = vtk.vtkActor(); ac.SetMapper(mp)
        if line:
            ac.GetProperty().SetColor(*line); ac.GetProperty().LightingOff()
        else:
            ac.GetProperty().SetAmbient(.35); ac.GetProperty().SetDiffuse(.7)
        return ac
    half = math.ceil((max(B.size[:2]) / 2 + 3) / 10) * 10
    g = np.arange(-half, half + 1, 10)
    P = np.array([[(x, -half, -.05), (x, half, -.05)] for x in g] + [[(-half, y, -.05), (half, y, -.05)] for y in g]).reshape(-1, 3)
    win = vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.SetMultiSamples(8); win.SetSize(1950, 700); win.SetNumberOfLayers(2)
    hidden = [(t[(col == rgb).all(1)], rgb) for rgb in ((215, 35, 35), (245, 160, 40))]
    for i, d in enumerate(((.75, -1.5, 1.0), (.75, -1.3, -1.35), (-.75, 1.3, -1.35))):
        ren = vtk.vtkRenderer(); ren.SetViewport(i / 3, 0, (i + 1) / 3, .92); ren.SetBackground(1, 1, 1)
        ren.AddActor(actor(v, t, col))
        fe = vtk.vtkFeatureEdges(); fe.SetInputData(actor(B.v, B.t).GetMapper().GetInput()); fe.SetFeatureAngle(28); fe.BoundaryEdgesOff(); fe.NonManifoldEdgesOff(); fe.ColoringOff(); fe.Update()
        em = vtk.vtkPolyDataMapper(); em.SetInputData(fe.GetOutput()); em.ScalarVisibilityOff(); em.SetResolveCoincidentTopologyToPolygonOffset()
        ea = vtk.vtkActor(); ea.SetMapper(em); ea.GetProperty().SetColor(.1, .1, .12); ea.GetProperty().LightingOff()
        ren.AddActor(ea)
        if i == 0:
            ren.AddActor(actor(P, np.arange(len(P)).reshape(-1, 2), line=(.70, .76, .82)))
        cam = ren.GetActiveCamera(); cam.SetPosition(*d); cam.SetFocalPoint(0, 0, 0); cam.SetViewUp(0, 0, 1); cam.ParallelProjectionOn(); ren.ResetCamera(); cam.Zoom(1.35 if i == 0 else 1.0)
        vtk.vtkLightKit().AddLightsToRenderer(ren)
        win.AddRenderer(ren)
        top = vtk.vtkRenderer(); top.SetLayer(1); top.SetViewport(*ren.GetViewport()); top.SetActiveCamera(cam)
        for q, rgb in hidden:
            if len(q):
                ac = actor(v, q); ac.GetProperty().SetColor(*(k / 255 for k in rgb)); ac.GetProperty().SetOpacity(.35); ac.GetProperty().LightingOff()
                top.AddActor(ac)
        win.AddRenderer(top)
    ren = vtk.vtkRenderer(); ren.SetViewport(0, .92, 1, 1); ren.SetBackground(1, 1, 1)
    tx = vtk.vtkTextActor(); tx.SetInput(title); tx.GetTextProperty().SetFontSize(22); tx.GetTextProperty().SetColor(*((.75, .1, .1) if bad else (.1, .1, .12))); tx.SetPosition(12, 16)
    ren.AddViewProp(tx); win.AddRenderer(ren)
    win.Render()
    f = vtk.vtkWindowToImageFilter(); f.SetInput(win); f.ReadFrontBufferOff(); f.Update()
    w = vtk.vtkPNGWriter(); w.SetFileName(path); w.SetInputConnection(f.GetOutputPort()); w.Write()
    win.Finalize()


def file_start(out):
    """first words in the file names of the plates: link, link_bench, link_coupon. Without them the folder of a builder has eight files called plate_1"""
    w = [q for q in os.path.abspath(out).replace('\\', '/').split('/mechanical/')[-1].split('/') if q != 'print']
    return '_'.join(w[1:] + ['coupon'] if w[0] == 'print_coupon' else w)


def plate_picture(path, plates):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    n = len(plates)
    c = min(3, n)
    fig, ax = plt.subplots(math.ceil(n / c), c, figsize=(5 * c, 5.5 * math.ceil(n / c)), squeeze=False)
    for a in ax.ravel():
        a.axis('off')
    for p, a in zip(plates, ax.ravel()):
        a.add_patch(plt.Rectangle((-110, -110), 220, 220, fc='#f2f4f6', ec='#8a94a0'))
        for it, g in zip(p['items'], p['shapes']):
            for q in parts_of(g):
                a.fill(*q.exterior.xy, fc='#5b8db8', ec='#24425c', lw=.8)
                for i in q.interiors:
                    a.fill(*i.xy, fc='#f2f4f6', ec='#24425c', lw=.4)
            m = g.representative_point()
            a.text(m.x, m.y, it['part'].replace(' ', '\n', 1), ha='center', va='center', fontsize=6.5)
        a.set_title(f"plate {p['n']}: {MATNAME[p['mat']]}, {p['nozzle']} nozzle, {hm(p['minutes'])}, {p['grams']:.0f} g", fontsize=10)
        a.set_aspect('equal'); a.set_xlim(-114, 114); a.set_ylim(-114, 114)
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)


# ================================================================ slicer
_DB = {}


def profile(printer, kind, name):
    """a profile with everything it inherits. Our own are in print_settings/, the others come with the slicer"""
    if printer not in _DB:
        db = _DB[printer] = {}
        for f in glob.glob(SLICER[printer][1] + '/*/**/*.json', recursive=True) + glob.glob(SETTINGS + '/*/*.json'):
            try:
                with open(f, encoding='utf-8') as q:
                    d = json.load(q)
            except ValueError:
                continue
            db[os.path.relpath(f, SETTINGS if f.startswith(SETTINGS) else SLICER[printer][1]).replace('\\', '/').split('/')[0], d.get('name')] = d
    db = _DB[printer]
    chain, n = [], name
    while n:
        if (kind, n) not in db:
            raise RuntimeError(f'{kind} profile "{n}" not found, looked in {SLICER[printer][1]} and {SETTINGS}')
        chain.append(db[kind, n])
        n = chain[-1].get('inherits')
    out = {}
    for c in chain[::-1]:
        for q in c.get('include', []):                                 # Bambu keeps the real start and end code of a printer in extra files
            if (kind, q) not in db:
                raise RuntimeError(f'"{q}", needed by "{name}", not found')
            out.update(db[kind, q])
        out.update(c)
    out.pop('inherits', None)
    out.pop('include', None)
    out.update({'name': name, 'type': kind, 'from': 'system'})
    return out


def setup(mat, nozzle):
    """printer and profile names for a material"""
    printer = 'AD5M' if mat in STIFF or not os.path.exists(SLICER['A1'][0]) else 'A1'
    nozzle = nozzle if mat == 'petcf' else 0.4
    lay = '0.30' if nozzle == .6 else '0.20'
    if nozzle not in (.4, .6):
        raise SystemExit(f'no profile for a {nozzle} nozzle, there is 0.4 and 0.6 in {SETTINGS}')
    return printer, SLICER[printer][2].format(nozzle), f"Gripper {'strong' if mat in STIFF else 'soft'} {lay} @{printer} {nozzle}", f'{FILAMENT[mat]} {nozzle} @{printer}'


def own_settings(it):
    """settings of one part that differ from the solid profile of its plate"""
    q = {}
    if it['fill'] < .99:
        q.update(wall_loops=str(it['walls'] or 4), sparse_infill_density=f"{it['fill'] * 100:.0f}%", sparse_infill_pattern='gyroid')
    elif it['walls']:
        q['wall_loops'] = str(it['walls'])
    if it['brim']:
        q.update(brim_type='outer_only', brim_width=str(it['brim']), brim_object_gap='0.1')
    if it['support']:
        q.update(enable_support='1', support_type='normal(auto)', support_style='snug', support_threshold_angle='40')
    if it.get('film'):
        q['counterbore_hole_bridging'] = 'sacrificiallayer'            # only Flash Studio (OrcaSlicer) knows it
    return q


def write_project(path, names, things, settings):
    """3MF project in the layout of Flash Studio (OrcaSlicer), with all settings and the own settings of every part, without a preview picture.
    The slicer could write it itself, but its version of 2026-12-23 crashes while it draws that picture"""
    from xml.sax.saxutils import quoteattr as q
    core = 'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"'
    top, head = '<?xml version="1.0" encoding="UTF-8"?>\n', f'<model unit="millimeter" xml:lang="en-US" {core}>\n'
    rel = 'http://schemas.openxmlformats.org/package/2006/relationships'
    model = 'http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel'
    meta = lambda k, v, d=4: f'{" " * d}<metadata key="{k}" value={q(str(v))}/>\n'
    res, items, rels, conf, files = '', '', '', '', {}
    for i, (f, (_, v, t, own)) in enumerate(zip(names, things), 1):
        a, b, file = 2 * i - 1, 2 * i, f'3D/Objects/{f}_{i}.model'
        lo, hi = v.min(0), v.max(0)
        c = (lo + hi) / 2
        files[file] = ''.join([top, head, ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n', f'  <object id="{a}" type="model">\n   <mesh>\n    <vertices>\n',
                               *('     <vertex x="%.9g" y="%.9g" z="%.9g"/>\n' % tuple(w) for w in v - c), '    </vertices>\n    <triangles>\n',
                               *('     <triangle v1="%d" v2="%d" v3="%d"/>\n' % tuple(w) for w in t), '    </triangles>\n   </mesh>\n  </object>\n </resources>\n <build/>\n</model>\n'])
        x, y, z = ('%.9g' % w for w in c)
        res += f'  <object id="{b}" type="model">\n   <components>\n    <component p:path={q("/" + file)} objectid="{a}" transform="1 0 0 0 1 0 0 0 1 {x} {y} {z}"/>\n   </components>\n  </object>\n'
        items += f'  <item objectid="{b}" transform="1 0 0 0 1 0 0 0 1 0 0 0" printable="1" auto_drop="1"/>\n'
        rels += f' <Relationship Target={q("/" + file)} Id="rel-{i}" Type="{model}"/>\n'
        conf += (f'  <object id="{b}">\n' + meta('name', f[:-4]) + meta('extruder', 1) + ''.join(meta(k, w) for k, w in own.items()) + f'    <part id="{a}" subtype="normal_part">\n' + meta('name', f, 6)
                 + meta('matrix', f'1 0 0 {x} 0 1 0 {y} 0 0 1 {z} 0 0 0 1', 6) + meta('source_file', f, 6) + meta('source_object_id', 0, 6) + meta('source_volume_id', 0, 6)
                 + meta('source_offset_x', x, 6) + meta('source_offset_y', y, 6) + meta('source_offset_z', z, 6) + '    </part>\n  </object>\n')
    conf += '  <plate>\n' + meta('plater_id', 1) + meta('plater_name', '') + meta('locked', 'false') + meta('filament_map_mode', 'Auto For Flush') + meta('gcode_file', '') + '  </plate>\n  <assemble>\n  </assemble>\n'
    files |= {
        '[Content_Types].xml': top + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
                               ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n <Default Extension="png" ContentType="image/png"/>\n'
                               ' <Default Extension="gcode" ContentType="text/x.gcode"/>\n</Types>\n',
        '_rels/.rels': top + f'<Relationships xmlns="{rel}">\n <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="{model}"/>\n</Relationships>\n',
        '3D/_rels/3dmodel.model.rels': top + f'<Relationships xmlns="{rel}">\n{rels}</Relationships>\n',
        '3D/3dmodel.model': top + head + ' <metadata name="Application">BambuStudio-02.06.00.51</metadata>\n <metadata name="OrcaSlicer">2.4.2</metadata>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
                            + f' <resources>\n{res} </resources>\n <build>\n{items} </build>\n</model>\n',
        'Metadata/project_settings.config': json.dumps(settings, indent=4),
        'Metadata/model_settings.config': top + f'<config>\n{conf}</config>\n'}
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as o:
        for n in sorted(files, key=lambda n: n != '[Content_Types].xml'):
            o.writestr(n, files[n])


def slicer(things, mat, nozzle, keep=None):
    """things = [(name, vertices around the bed centre, triangles, own settings)]. Returns (minutes, grams). keep = path for the 3MF project"""
    printer, mn, pn, fn = setup(mat, nozzle)
    exe, _, _, mid = SLICER[printer]
    if not os.path.exists(exe):
        raise RuntimeError(f'slicer not found: {exe}')
    cfg = {k: profile(printer, k, n) for k, n in (('machine', mn), ('process', pn), ('filament', fn))}
    H = hashlib.sha1(json.dumps([cfg, [(n, s) for n, _, _, s in things]], sort_keys=True).encode())
    for _, v, t, _ in things:
        H.update(np.round(v, 3).astype(np.float32).tobytes() + t.astype(np.int32).tobytes())
    os.makedirs(CACHE, exist_ok=True)
    memo = os.path.join(CACHE, H.hexdigest()[:20] + '.json')
    if os.path.exists(memo) and (not keep or os.path.exists(memo[:-5] + '.3mf')):
        if keep:
            shutil.copy(memo[:-5] + '.3mf', keep)
        return tuple(json.load(open(memo)))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        for k, d in cfg.items():
            with open(f'{tmp}/{k}.json', 'w', encoding='utf-8') as f:
                json.dump(d, f)
        names = []
        for n, v, t, _ in things:
            f = re.sub(r'[^\w .-]', '_', n)
            while f + '.stl' in names:
                f += ' b'
            names.append(f + '.stl')
            write_stl(f'{tmp}/{f}.stl', v + np.array([mid[0], mid[1], 0]), t)

        def run(wanted, *a):
            # an empty data folder (Bambu has no such option and needs none) and relative names: nobody's settings are touched
            # and no path of this computer gets into the files
            si = subprocess.STARTUPINFO(); si.dwFlags |= subprocess.STARTF_USESHOWWINDOW; si.wShowWindow = 0
            own = ['--datadir', os.path.join(tmp, 'data')] if printer == 'AD5M' else []
            with open(tmp + '/log.txt', 'w+', encoding='utf-8', errors='replace') as log:
                p = subprocess.Popen([exe, *own, '--debug', '2', '--arrange', '0', '--orient', '0', '--outputdir', '.', *a], cwd=tmp, stdout=log, stderr=log, stdin=subprocess.DEVNULL, startupinfo=si)
                t0 = ready = time.time()
                try:
                    while p.poll() is None:
                        time.sleep(.2)
                        if not glob.glob(tmp + '/' + wanted):
                            ready = time.time()
                        if time.time() - ready > 60 or time.time() - t0 > 900:       # now and then a slicer hangs after its work is done
                            break
                finally:                                                             # also after Ctrl+C
                    if p.poll() is None:
                        p.kill()
                        p.wait()
                log.seek(0)
                q = [q for q in log.read().splitlines() if '[error]' in q.lower() and not re.search('opengl|glfw|glad', q.lower())]
            return p.returncode, q
        os.mkdir(tmp + '/data')
        load = ('--load-settings', 'machine.json;process.json', '--load-filaments', 'filament.json')
        if printer == 'AD5M':
            rc, err = run('all.json', *load, '--export-settings', 'all.json', names[0])
            if not os.path.exists(tmp + '/all.json'):
                raise RuntimeError(f'slicer could not read the settings (code {rc}): ' + ' | '.join(err[-3:]))
            with open(tmp + '/all.json', encoding='utf-8') as f:
                write_project(tmp + '/b.3mf', names, things, json.load(f))
        else:
            rc, err = run('a.3mf', *load, '--export-3mf', 'a.3mf', *names)
            if not os.path.exists(tmp + '/a.3mf'):
                raise RuntimeError(f'slicer could not build the plate (code {rc}): ' + ' | '.join(err[-3:]))
            with zipfile.ZipFile(tmp + '/a.3mf') as z, zipfile.ZipFile(tmp + '/b.3mf', 'w', zipfile.ZIP_DEFLATED) as o:
                for n in z.namelist():
                    b = z.read(n)
                    if n.endswith('model_settings.config'):
                        s = b.decode('utf-8')
                        for f, (_, _, _, own) in zip(names, things):
                            k = f'<metadata key="name" value="{f}"/>'
                            s = s.replace(k, k.replace('.stl', '') + ''.join(f'\n    <metadata key="{a}" value="{c}"/>' for a, c in own.items()), 1)
                        b = s.encode('utf-8')
                    o.writestr(n, b)
        rc, err = run('*.gcode', '--slice', '0', 'b.3mf')
        g = glob.glob(tmp + '/*.gcode')
        if not g:
            raise RuntimeError(f'slicer gave no result (code {rc}): ' + ' | '.join(err[-3:]))
        with open(g[0], encoding='utf-8', errors='replace') as f:
            s = f.read(20000)
        h = re.search(r'(?:total estimated time|estimated printing time \(normal mode\))\s*[:=]\s*(?:(\d+)d )?(?:(\d+)h )?(?:(\d+)m )?(\d+)s', s)
        w = re.search(r'(?:total filament weight \[g\]|total filament used \[g\]|filament used \[g\])\s*[:=]\s*([\d.]+)', s)
        if not h or not w:
            raise RuntimeError('time or weight not found in the sliced file')
        d, ho, mi, se = (int(q or 0) for q in h.groups())
        res = (d * 1440 + ho * 60 + mi + se / 60, float(w[1]))
        json.dump(res, open(memo, 'w'))
        if keep:
            shutil.copy(tmp + '/b.3mf', memo[:-5] + '.3mf')
            shutil.copy(tmp + '/b.3mf', keep)
    return res


# ================================================================ plates
def pack(items, plates, room, together=()):
    """longest print first, always onto the plate with the least work that still has room. 1 mm raster, 5 mm between parts.
    together = groups of part names that go onto one plate, so that they shrink the same way. A second equal part of a group is turned by 90 degrees"""
    from scipy.ndimage import binary_dilation
    from scipy.signal import fftconvolve
    N = PLATE
    out = [dict(items=[], pos=[], load=0.0, occ=np.zeros((N, N), np.float32)) for _ in range(plates)]

    def mask(g):
        x0, y0, x1, y1 = g.bounds
        X, Y = np.meshgrid(np.arange(x0 + .5, x1 + .5), np.arange(y0 + .5, y1 + .5))
        return shapely.contains_xy(g, X, Y).astype(np.float32), (x0, y0)
    for it in sorted(items, key=lambda q: -q['minutes']):
        turns = [a for a in (0, 90) if a % 90 in it['angles'] or 0 in it['angles']] or [it['angles'][0]]
        forms = [(a, *mask(affinity.rotate(it['shadow'], a, origin=(0, 0)).buffer(it['margin']))) for a in turns]
        done = False
        group = next((set(g) for g in together if it['part'] in g), set())
        mates = lambda p: [(i['part'], q[0]) for i, q in zip(p['items'], p['pos']) if i['part'] in group]
        for p in sorted(out, key=lambda q: (not mates(q), q['load'])) + [None]:
            if p is None:
                p = dict(items=[], pos=[], load=0.0, occ=np.zeros((N, N), np.float32))
                out.append(p)
            grown = binary_dilation(p['occ'] > 0, iterations=room).astype(np.float32)
            best = None
            used = {a for n, a in mates(p) if n == it['part']}
            for a, m, (x0, y0) in [f for f in forms if f[0] not in used] or forms:
                if m.shape[0] > N or m.shape[1] > N:
                    continue
                hit = fftconvolve(grown, m[::-1, ::-1], mode='valid') > .5
                yy, xx = np.where(~hit)
                if len(yy):
                    k = np.argmin(np.maximum(yy + m.shape[0], xx + m.shape[1]) * 1000 + yy + xx)
                    c = (max(yy[k] + m.shape[0], xx[k] + m.shape[1]), a, m, yy[k], xx[k], x0, y0)
                    if best is None or c[0] < best[0]:
                        best = c
            if best:
                _, a, m, y, x, x0, y0 = best
                p['occ'][y:y + m.shape[0], x:x + m.shape[1]] += m
                p['items'].append(it); p['load'] += it['minutes']
                p['pos'].append((a, x - x0, y - y0))
                done = True
                break
        if not done:
            raise RuntimeError(f"{it['part']} does not fit on a plate")
    out = [p for p in out if p['items']]
    for p in out:                                                      # to the middle of the bed
        yy, xx = np.where(p['occ'] > 0)
        dx, dy = (xx.min() + xx.max() + 1) / 2, (yy.min() + yy.max() + 1) / 2
        p['pos'] = [(a, x - dx, y - dy) for a, x, y in p['pos']]
        p['shapes'] = [affinity.translate(affinity.rotate(i['shadow'], a, origin=(0, 0)), x, y) for i, (a, x, y) in zip(p['items'], p['pos'])]
    return out


def on_bed(it):
    """points of a part, turned on the bed when it only fits diagonally"""
    a = math.radians(it['angles'][0])
    if not a:
        return it['B'].v
    v = it['B'].v @ np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
    return v - np.append((v.min(0) + v.max(0))[:2] / 2, 0)


def hm(m):
    m = round(m)
    return f'{m // 60} h {m % 60:02d}'


# ================================================================ the job
def main(argv):
    t0 = time.time()
    kw = dict(q.split('=', 1) for q in argv[1:] if '=' in q)
    pos = [q for q in argv[1:] if '=' not in q]
    if set(kw) - {'out', 'nozzle', 'printers', 'swap'}:
        raise SystemExit(f"unknown option {sorted(set(kw) - {'out', 'nozzle', 'printers', 'swap'})}, there is out= nozzle= printers= swap=")
    if kw.get('nozzle', '0.4') not in ('0.4', '0.6'):
        raise SystemExit(f'nozzle={kw["nozzle"]}: there are settings for 0.4 and 0.6 only, see {SETTINGS}')
    if not re.fullmatch('[1-9]', kw.get('printers', '4')):
        raise SystemExit(f'printers={kw["printers"]}: use a number from 1 to 9')
    if not all(re.fullmatch(r'(\w+):(\w+)', q) and q.split(':')[1] in WALL for q in kw.get('swap', 'petcf:petcf').split(',')):
        raise SystemExit(f'swap={kw["swap"]}: write it like swap=asagf:petcf, materials are {sorted(WALL)}')
    only_check = 'check' in pos
    pick = [q for q in pos if q != 'check']
    table = os.path.join(argv[0] if os.path.isabs(argv[0]) else os.path.join(os.path.dirname(HERE), argv[0]), 'table.py')
    if not os.path.exists(table):
        raise SystemExit(f'no table: {table}')
    import cadkit_local                                                # noqa: F401
    import fx_local
    fx_local.QUIET = True
    A = Asm(argv[0])
    out = os.path.abspath(kw.get('out') or os.path.join(A.dir, 'print', *(['some'] if pick else [])))
    swap = dict(q.split(':') for q in kw.get('swap', '').split(',') if q)
    count = {}
    for c in A.T.CH:
        count[c[1]] = count.get(c[1], 0) + 1
    names = [n for n, d in A.T.PARTS.items() if d.get('kind') == 'printed' and count.get(n) and (not pick or any(fnmatch.fnmatch(n.lower(), p.lower()) for p in pick))]
    if not names:
        raise SystemExit((f'no printed part is called {" or ".join(pick)}. ' if pick else 'no printed parts found. ') + 'Printed parts of this table (kind="printed" and placed in CH): '
                         + (', '.join(n for n, d in A.T.PARTS.items() if d.get('kind') == 'printed' and count.get(n)) or 'none'))
    for d, e in (('stl', 'stl'), ('3mf', '3mf'), ('shots', 'png')) + ((('plates', '3mf'),) if not only_check else ()):
        os.makedirs(os.path.join(out, d), exist_ok=True)
        if os.path.exists(out + '/parts.csv'):                         # our own folder from an earlier run
            for f in glob.glob(f'{glob.escape(out)}/{d}/*.{e}'):       # nobody should print a part that is no longer in the table
                os.remove(f)
    print(f'{A.T.NAME}: {len(names)} different printed parts, {sum(count[n] for n in names)} pieces -> {out}\n')
    print(f"{'part':24s} {'pcs':>3s} {'material':8s} {'up':>4s} {'from':6s} {'size on the bed':>17s} {'first':>6s} {'warp':4s} {'>45':>6s} {'bridge':>6s}  result")
    print(f"{'':24s} {'':3s} {'':8s} {'':4s} {'':6s} {'mm':>17s} {'mm2':>6s} {'':4s} {'mm2':>6s} {'mm':>6s}", flush=True)
    items, missing = [], []
    for n in names:
        d = A.T.PARTS[n]
        mat = swap.get(d.get('mat'), d.get('mat'))
        if mat not in WALL:
            print(f'{n:24s} material {mat!r} unknown, use one of {sorted(WALL)}: skipped')
            missing.append(f'{n}: material {mat!r} unknown')
            continue
        noz = float(d.get('nozzle') or kw.get('nozzle') or .4) if mat == 'petcf' else .4
        up, B, r, how, text = direction(A, n, mat, .3 if noz == .6 else .2)
        solid = re.search(r'\bsolid\b|100 ?%', text)
        fill = d.get('fill') or (float(m[1]) / 100 if not solid and (m := re.search(r'(\d+) ?% (?:in)?fill', text)) else 1.0)
        walls = d.get('walls') or (int(m[1]) if not solid and (m := re.search(r'(\d+) walls', text)) else None)
        if walls and walls < 5 and fill > .99 and not d.get('fill') and mat in STIFF and not solid:
            fill = .4                                                  # the script names a small number of walls: a cover, not a solid part
        notes = list(r['notes'])
        if d.get('load') is not None:
            a = abs(vec(d['load']) @ up)
            r['load_angle'] = math.degrees(math.asin(min(1, a)))
            if r['load_angle'] > 30:
                r['problems'].append(('load', f"main load runs {r['load_angle']:.0f} degrees out of the layers, only half the strength there"))
        r['problems'].sort(key=lambda q: -(WEIGHT.get(q[0], 20) or 1))
        if d.get('film') and mat in STIFF:
            r['problems'] = [q for q in r['problems'] if q[0] != 'hole']
            notes.append('one thin layer closes the hole above the pocket, push it through after printing')
        kinds = {k for k, _ in r['problems']}
        need = bool(kinds & {'air', 'ledge', 'slope', 'bridge'})       # supports help
        it = dict(part=n, text=text, mat=mat, film=bool(d.get('film')) and mat in STIFF, nozzle=noz, up=name_of(up), how=how, count=count[n], fill=fill, walls=walls, brim=d['brim'] if d.get('brim') is not None else r.get('brim', 5), support=bool(d.get('support', need)), shadow=B.shadow(), angles=r['angles'] or [0],
                  B=B, r=r, cad_grams=A.grams(n))
        room = math.floor((PLATE - 1.6 - (max(B.size[:2]) if it['angles'][0] == 0 else BED)) / 2)
        if it['brim'] > room:
            notes.append(f'room for a brim of only {max(0, room)} mm')
        it['brim'] = max(0, min(it['brim'], room))
        it['margin'] = max(it['brim'], min(3, max(0, room)) if it['support'] else 0) + .7
        items.append(it)
        if it['support']:
            notes.append('sliced with supports')
        span = max([b[0] for b in r['bridges']] or [0])
        verdict = 'ok' if not r['problems'] else 'FIX' if need or kinds & {'size', 'mesh', 'strip'} else 'LOOK'
        it['verdict'] = verdict
        s = ' x '.join(f'{q:.0f}' for q in B.size)
        print(f"{n:24.24s} {count[n]:3d} {MATNAME[mat]:8s} {it['up']:>4s} {how:6s} {s:>17s} {r.get('first_area', 0):6.0f} {r.get('warp', ''):4s} {r['steep_area']:6.0f} {span:6.1f}  {verdict}" + (f" ({'; '.join(notes)})" if notes else ''), flush=True)
        for k, q in r['problems']:
            print(f"{'':24s}     - {q}")
        f = re.sub(r'[^\w.-]', '_', n)
        write_stl(f'{out}/stl/{f}.stl', on_bed(it), B.t)
        write_3mf(f'{out}/3mf/{f}.3mf', n, on_bed(it), B.t)
        picture(f'{out}/shots/{f}.png', f"{n}: {name_of(up)} up ({how}), {verdict}" + (': ' + r['problems'][0][1] if r['problems'] else ''), B, r, verdict == 'FIX')
    guess = [i for i in items if i['how'] == 'guess']
    if guess:
        print("\nup = guess: the script gives no direction in numbers. If the guess is right, nothing to do. Else add up='-z' (or so) in the table.")
        for i in guess:
            say = re.search(r'[^.\n]*\bprint[^.\n]*', i['text']) or re.search(r'Print directions?[^\n]*', sys.modules[A.T.PARTS[i['part']]['make'].split('.')[0]].__doc__ or '')
            print(f"   {i['part']}: {i['up']}" + (f', the script says "{say[0].strip()}"' if say else ''))
    if not only_check and items:
        plates_job(A, items, missing, out, int(kw.get('printers', 4)))
    save(items, out, keep=only_check)
    if only_check and os.path.exists(out + '/PLATES.md'):
        print('\nPLATES.md and plates/ are from an earlier run. Run again without check to renew them.')
    print(f'\n({time.time() - t0:.0f} s)')
    return 1 if missing or any(i['verdict'] == 'FIX' for i in items) else 0


def save(items, out, keep=False):
    import csv
    if keep and os.path.exists(out + '/parts.csv'):                    # a check does not slice: time and weight of the last full run stay, as long as the part is the same
        with open(out + '/parts.csv', newline='', encoding='utf-8') as f:
            old = {r['part']: r for r in csv.DictReader(f)}
        for i in items:
            o = old.get(i['part'])
            if o and o['minutes_each'] and (float(o['nozzle_mm']), o['up']) == (i['nozzle'], i['up']) and abs(float(o['grams_solid_cad']) - i['cad_grams']) < .1:
                i['minutes'], i['grams'] = float(o['minutes_each']), float(o['grams_each'])
    with open(out + '/parts.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow('part,pieces,material,nozzle_mm,up,direction_from,size_x_mm,size_y_mm,size_z_mm,first_layer_mm2,warp_risk,steep_mm2,longest_bridge_mm,height_to_width,walls,fill,brim_mm,supports,result,remarks,minutes_each,grams_each,grams_solid_cad'.split(','))
        for i in items:
            r = i['r']
            w.writerow([i['part'], i['count'], MATNAME[i['mat']], i['nozzle'], i['up'], i['how'], *r['size'], round(r.get('first_area', 0)), r.get('warp'), round(r['steep_area']), max([b[0] for b in r['bridges']] or [0]),
                        round(r.get('tall', 0), 1), i['walls'] or '', i['fill'], i['brim'], i['support'], i['verdict'], '; '.join(q for _, q in r['problems']), round(i.get('minutes', 0), 1) or '', round(i.get('grams', 0), 1) or '', round(i['cad_grams'], 1)])


def plates_job(A, items, missing, out, printers):
    print('\nslicing ...', flush=True)
    good = []
    for it in items:
        if any(k == 'size' for k, _ in it['r']['problems']):
            print(f"   {it['part']}: too big, not sliced")
            missing.append(f"{it['part']}: too big for the printer")
            continue
        try:
            it['minutes'], it['grams'] = slicer([(it['part'], on_bed(it), it['B'].t, own_settings(it))], it['mat'], it['nozzle'])
        except RuntimeError as e:
            print(f"   {it['part']}: {e}")
            missing.append(f"{it['part']}: {e}")
            continue
        good.append(it)
        print(f"   {it['part']:24s} {it['minutes']:6.0f} min {it['grams']:7.1f} g each" + (f", {it['walls'] or 4} walls, {it['fill'] * 100:.0f} % fill" if it['fill'] < .99 else ', solid') + (', brim' if it['brim'] else ''), flush=True)
    groups = {}
    for it in good:
        groups.setdefault((it['mat'], it['nozzle']), []).extend([it] * it['count'])
    plates = []
    for (mat, noz), its in sorted(groups.items(), key=lambda g: -sum(i['minutes'] for i in g[1])):
        total = sum(i['minutes'] for i in its)
        want = min(printers, max(1, math.ceil(total / 150)))           # a plate under 2.5 hours is not worth a second printer
        for p in pack(its, want if mat in STIFF else 1, 5, getattr(A.T, 'TOGETHER', ())):
            plates.append(dict(p, mat=mat, nozzle=noz))
    free = {f'5M no. {k + 1}': 0.0 for k in range(printers)} | {'A1': 0.0}
    rows = []
    for k, p in enumerate(plates, 1):
        p['n'] = k
        th = []
        for it, (a, x, y) in zip(p['items'], p['pos']):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            th.append((it['part'], it['B'].v @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + np.array([x, y, 0]), it['B'].t, own_settings(it)))
        try:
            p['minutes'], p['grams'] = slicer(th, p['mat'], p['nozzle'], f"{out}/plates/{file_start(out)}_plate_{k}_{MATNAME[p['mat']].replace(' ', '_')}_{p['nozzle']}.3mf")
        except RuntimeError as e:
            print(f'   plate {k}: {e}\n   plate {k}: no 3MF, time and grams are the sum of its parts')
            p['minutes'], p['grams'] = p['load'], sum(i['grams'] for i in p['items'])
        kind, _, _, fn = setup(p['mat'], p['nozzle'])
        same = [q['who'] for q in plates[:k - 1] if {i['part'] for i in q['items']} & set(getattr(A.T, 'ONE_PRINTER', ())) and {i['part'] for i in p['items']} & set(A.T.ONE_PRINTER)]
        who = p['who'] = same[0] if same else 'A1' if kind == 'A1' else min((q for q in free if q != 'A1'), key=lambda q: free[q])
        second = free[who] > 0
        free[who] += p['minutes'] + 15
        price = float(profile(kind, 'filament', fn)['filament_cost'][0])
        p['cost'] = p['grams'] / 1000 * price * USD
        cnt = {}
        for it in p['items']:
            cnt[it['part']] = cnt.get(it['part'], 0) + 1
        rows.append((k, who + (', later' if second else ''), ', '.join(f'{c} x {n}' for n, c in cnt.items()), p['nozzle'], MATNAME[p['mat']], hm(p['minutes']), f"{p['grams']:.0f}", f"{p['cost']:.2f}"))
    if not plates:
        print('nothing to put on a plate: ' + '; '.join(missing))
        return
    head = ('Plate', 'Printer', 'Parts', 'Nozzle', 'Material', 'Time', 'Grams', 'US$')
    tot = ('', '', 'all plates', '', '', hm(sum(p['minutes'] for p in plates)), f"{sum(p['grams'] for p in plates):.0f}", f"{sum(p['cost'] for p in plates):.2f}")
    text = [f'# Print plates: {A.T.NAME}', '', 'Written by `cadkit/printing.py`. Time and grams come from the slicer, they are calculated until somebody has printed and measured. Heating up is not counted.',
            f'Written on {time.strftime("%Y-%m-%d %H:%M")} for ' + f'{sum(i["count"] for i in items)} printed pieces.',
            'The plates are in `plates/` as 3MF projects with all settings inside. Open them in Flash Studio (Flashforge) or Bambu Studio (A1).', '',
            '| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(map(str, r)) + ' |' for r in rows + [tot]]
    text += ['', f"With all printers running, everything takes about {hm(max(free.values()))}, with 15 minutes for heating and changing per plate."]
    if getattr(A.T, 'ONE_PRINTER', ()):
        text += ['', f"**One printer, one spool:** print {' and '.join(A.T.ONE_PRINTER)} one after the other on the same printer, then both shrink the same way and fit to each other. In a hurry take two printers and measure both parts before you go on."]
    if missing:
        text += ['', '**Not on any plate:**', ''] + ['- ' + q for q in missing]
    fix = [f"- {i['part']}: {'; '.join(q for _, q in i['r']['problems'])}" for i in items if i['verdict'] == 'FIX']
    if fix:
        text += ['', 'These parts need a change or supports. Those with too long bridges, ledges or slopes were sliced with supports, look at them in the slicer first:', ''] + fix
    with open(out + '/PLATES.md', 'w', encoding='utf-8') as f:
        f.write('\n'.join(text) + '\n')
    plate_picture(out + '/plates.png', plates)
    print('\n' + '\n'.join(text[6:]))


if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'):
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1:]))
