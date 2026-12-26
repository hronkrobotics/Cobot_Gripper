"""Workshop drawings of the machined parts, made from the table of a gripper (same table.py as asm.py). Guide: DRAWINGS.md

    python drawing.py rail                      all machined parts -> mechanical/rail/drawings: PDF, STEP, DXF of each part, machining.csv, warnings.txt
    python drawing.py rail "Motor Plate" [...]  only these parts, csv stays as it is. Any part of the table works, printed ones too
    python drawing.py rail out=C:/some/folder   other output folder
    python drawing.py rail list                 only prints the holes that were found, writes nothing

Optional extras for the drawing. All of them may be missing. Write them in table.py as DRAW = {'Part Name': dict(...)}, or in the PARTS entry as draw=dict(...):
    threads={2.5: 'M3', 4.2: ('M5', 14)}   thread per drill diameter, or (thread, depth of full thread).  plain=[5.0]  this diameter is not a tap drill
    tol={12: 'h6', 6.05: '+0.05/0'}        tolerance of a diameter, or of the width of a slot or pocket.   notes=['...']   finish='...'   material='...'   qty=2   rev='B'
    front='-y'                             side of the part that the main view looks at (its own axes).    section='x=12.5' or 'y=30' in drawing numbers, or None
    gdt=dict(datums=[...], frames=[...])   GD&T per ASME Y14.5-2018, see DRAWINGS.md. A printed part with gdt gets an inspection sheet:
    views=['+y', 'x=0']                    its views: seen from +y, cut at x = 0. Axes of the part script.    layer=0.2   layer height on that sheet
    python drawing.py link inspect [part]   inspection sheets of the printed parts -> mechanical/link/drawings/inspect_<part>.pdf
    python drawing.py link features "Part"  everything in the part that a gdt entry can name, with coordinates to copy
Without them the tool reads: feature names with "M3 thread" in the part script, the words after "Tight:" in the docstring of the part ("dowel holes 3.0 +0.02/+0.06",
"seat dia 12 h6"), and the screws of the table that sit in a hole and have "thread" in FITS.
"""
import csv
import fnmatch
import importlib
import inspect
import math
import os
import re
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import asm                                                                # noqa: E402
import gdt                                                                # noqa: E402
from frames import inverse, matrix4, mul                                  # noqa: E402

CREDIT = 'Design: Haroon Khalid, HRONK Robotics'
STATUS = 'CALCULATED DESIGN, NOT BUILT YET'
# drawing notes of the shared parts of common/core_parts.py. DRAW in table.py goes over this
DRAW = {
    'Robot Plate': dict(notes=['The edges with the threaded holes: flat, and square to the back face, within 0.05.']),
    'Motor Plate': dict(notes=['Front and back face parallel within 0.03.']),
    'Hub Rail': dict(notes=['The two outside diameters with a tolerance run true to each other within 0.02.']),
    'Hub Link': dict(notes=['The two outside diameters with a tolerance run true to each other within 0.02.']),
}
# thread: (pitch, tap drill)
FIELDS = ('threads', 'plain', 'tol', 'notes', 'finish', 'material', 'qty', 'rev', 'front', 'section', 'gdt', 'views', 'layer')
TAP = {'M2': (.4, 1.6), 'M2.5': (.45, 2.05), 'M3': (.5, 2.5), 'M4': (.7, 3.3), 'M5': (.8, 4.2), 'M6': (1.0, 5.0), 'M8': (1.25, 6.8), 'M10': (1.5, 8.5)}
MATERIAL = {'6061': 'Aluminium 6061-T6', 'steel': 'Steel C45 (45#)', 'stainless': 'Stainless steel SUS304', 'brass': 'Brass H59', 'pom': 'POM', 'petcf': 'PET-CF, printed', 'asagf': 'ASA-GF, printed'}
SCALES = (10, 5, 2, 1, .5, .2, .1)
EPS = .02


def fmt(v, n=2):
    s = f'{v + 0:.{n}f}'
    s = s.rstrip('0').rstrip('.') if n else s
    return '0' if s in ('-0', '') else s


def pos(v):
    """position or size: two decimals, three when the third one counts (2.975)"""
    return fmt(v, 2 if abs(v - round(v, 2)) < .0021 else 3)


def scale_text(s):
    return f'{fmt(s)}:1' if s >= 1 else f'1:{fmt(1 / s)}'


# ============================================================================ geometry
def _cyl(f):
    """(kind, axis point, axis direction, t0, t1, r0, r1, angle, internal) of a cylinder or cone face, else None"""
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.BRepTools import BRepTools
    from OCP.GeomAbs import GeomAbs_Cone, GeomAbs_Cylinder
    from OCP.gp import gp_Pnt, gp_Vec
    from OCP.TopAbs import TopAbs_REVERSED
    a = BRepAdaptor_Surface(f.wrapped)
    k = a.GetType()
    if k not in (GeomAbs_Cylinder, GeomAbs_Cone):
        return None
    u0, u1, v0, v1 = BRepTools.UVBounds_s(f.wrapped)
    if k == GeomAbs_Cylinder:
        c = a.Cylinder()
        r0 = r1 = c.Radius()
        t0, t1 = v0, v1
    else:
        c = a.Cone()
        s = c.SemiAngle()
        t0, t1 = v0 * math.cos(s), v1 * math.cos(s)
        r0, r1 = c.RefRadius() + v0 * math.sin(s), c.RefRadius() + v1 * math.sin(s)
    ax = c.Axis()
    p, d = ax.Location(), ax.Direction()
    p, d = np.array([p.X(), p.Y(), p.Z()]), np.array([d.X(), d.Y(), d.Z()])
    q, du, dv = gp_Pnt(), gp_Vec(), gp_Vec()
    a.D1((u0 + u1) / 2, (v0 + v1) / 2, q, du, dv)
    n = du.Crossed(dv)
    n = np.array([n.X(), n.Y(), n.Z()]) * (-1 if f.wrapped.Orientation() == TopAbs_REVERSED else 1)
    q = np.array([q.X(), q.Y(), q.Z()])
    out = q - p - d * ((q - p) @ d)
    if d[np.argmax(abs(d) > .5)] < 0:                                  # one common sign
        d, t0, t1, r0, r1 = -d, -t1, -t0, r1, r0
    b = p @ d
    return 'cyl' if k == GeomAbs_Cylinder else 'cone', p - d * b, d, t0 + b, t1 + b, abs(r0), abs(r1), u1 - u0, n @ out < 0


def torus(shape):
    """rounds of a turned part: (small radius, distance from the axis, z)"""
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.GeomAbs import GeomAbs_Torus
    out = set()
    for f in shape.faces():
        a = BRepAdaptor_Surface(f.wrapped)
        if a.GetType() == GeomAbs_Torus:
            p = a.Value((a.FirstUParameter() + a.LastUParameter()) / 2, (a.FirstVParameter() + a.LastVParameter()) / 2)
            out.add((round(a.Torus().MinorRadius(), 2), round(math.hypot(p.X(), p.Y()), 2), round(p.Z(), 2)))
    return sorted(out)


def solid_test(shape):
    """function: is this point inside the material?"""
    from OCP.BRepClass3d import BRepClass3d_SolidClassifier
    from OCP.gp import gp_Pnt
    from OCP.TopAbs import TopAbs_IN
    cl = [BRepClass3d_SolidClassifier(s.wrapped) for s in shape.solids()]

    def inside(p):
        for c in cl:
            c.Perform(gp_Pnt(*map(float, p)), 1e-4)
            if c.State() == TopAbs_IN:
                return True
        return False
    return inside


class Hole:
    """coaxial stack of cylinders and cones, seen from its opening. d = direction INTO the material, p = axis point at the opening"""

    def __init__(self, p, d, segs, through, other_open):
        self.p, self.d, self.segs, self.through = p, d, segs, through     # segs: (kind, from, to, r at from, r at to), from = 0 at the opening
        cy = [s for s in segs if s[0] == 'cyl']
        self.r = min(s[3] for s in cy)
        self.drill = max((s for s in cy if abs(s[3] - self.r) < 1e-3), key=lambda s: s[2])
        self.start = min(s[1] for s in cy if abs(s[3] - self.r) < 1e-3)
        self.depth = self.drill[2]
        self.rmax = max(max(s[3], s[4]) for s in segs)
        self.thread = None                                                # (name, full depth or None)
        self.tol = ''
        self.length = max(s[2] for s in segs)
        self.broken = False                                               # the circle is not closed, it cuts another shape

    def key(self):
        return (tuple(np.round(self.d, 2) + 0.0), self.through, tuple((s[0], round(s[1], 1), round(s[2], 1), round(s[3], 2), round(s[4], 2)) for s in self.segs))

    def text(self, at=0.0):
        """words for the hole table, at = how deep the opening sits below the outer face"""
        d, out = 2 * self.r, []
        t = self.tol and f' {self.tol}'
        if self.thread:
            n, full = self.thread
            p, _ = TAP[n]
            if self.through and full:
                out.append(f'{n} x {p:g} - 6H, full thread {fmt(full)} deep, tap drill Ø{fmt(d)} through')
            elif self.through:
                out.append(f'{n} x {p:g} - 6H through, tap drill Ø{fmt(d)}')
            else:
                out.append(f'{n} x {p:g} - 6H, full thread {fmt(full)} deep, tap drill Ø{fmt(d)} x {fmt(self.depth - self.start if self.start > EPS else self.depth)} deep')
        else:
            out.append(f'Ø{fmt(d)}{t} ' + ('through' if self.through else f'x {fmt(self.depth)} deep'))
        L = self.length
        for k, a, b, r0, r1 in self.segs:
            rear = self.through and (a + b) / 2 > (self.start + self.drill[2]) / 2
            side = ', other side: ' if rear else ', '
            if k == 'cyl' and r0 > self.r + 1e-3:
                if b - a < .31 and any(q[0] == 'cone' and max(q[3], q[4]) > r0 - .11 for q in self.segs):
                    continue                                              # only the rim of a countersink
                e = (L - a) if rear else b
                out.append(f'{side}counterbore Ø{fmt(2 * r0)}{" " + self.wide_tol[round(2 * r0, 2)] if round(2 * r0, 2) in self.wide_tol else ""} x {fmt(e)} deep')
            elif k == 'cone' and min(r0, r1) > .05:
                big, w = max(r0, r1), abs(math.degrees(2 * math.atan2(r1 - r0, b - a)))
                if big - min(r0, r1) < .61 and abs(w - 90) < 2:
                    out.append(f'{side}edge {fmt(big - min(r0, r1))} x 45°')
                else:
                    out.append(f'{side}countersink {fmt(w, 0)}° to Ø{fmt(2 * big, 1)}')
        if at > EPS:
            out.append(f'. Starts {fmt(at)} below the outer face')
        return ''.join(out)

    wide_tol = {}


def find_holes(shape, inside):
    segs = []                                                             # [axis point, dir, [seg]]
    other = []
    for f in shape.faces():
        c = _cyl(f)
        if c is None:
            continue
        kind, p, d, t0, t1, r0, r1, ang, internal = c
        if not internal:
            other.append(c)
            continue
        for g in segs:
            if abs(g[1] @ d) > .99999 and np.linalg.norm(g[0] - p) < .015:
                break
        else:
            g = [p, d, []]
            segs.append(g)
        for s in g[2]:
            if s[0] == kind and abs(s[1] - t0) < .01 and abs(s[2] - t1) < .01 and abs(s[3] - r0) < .005:
                s[5] += ang
                break
        else:
            g[2].append([kind, t0, t1, r0, r1, ang])
    bb = shape.bounding_box()
    far = max(bb.size.X, bb.size.Y, bb.size.Z)
    free = lambda p, d: not any(inside(p + d * k) for k in np.linspace(.05, far, 25))       # nothing in the way of the drill
    holes, partial = [], []
    for p, d, ss in segs:
        full = sorted([s for s in ss if s[5] > math.radians(200)], key=lambda s: (s[1], s[2]))
        partial += [(p, d, s) for s in ss if s[5] <= math.radians(200)]
        run = []
        for s in full + [None]:
            if run and (s is None or s[1] > max(q[2] for q in run) + .02):
                a, b = min(q[1] for q in run), max(q[2] for q in run)
                if any(q[0] == 'cyl' for q in run):
                    oa, ob = not inside(p + d * (a - .05)), not inside(p + d * (b + .05))
                    ra = max(max(q[3], q[4]) for q in run if q[1] < a + .02)
                    rb = max(max(q[3], q[4]) for q in run if q[2] > b - .02)
                    flip = (ob and not oa) or (oa and ob and (rb > ra + .01 or (abs(ra - rb) < .01 and free(p + d * b, d) and (d[np.argmax(abs(d))] > 0 or not free(p + d * a, -d)))))   # equal ends: opens to the viewer (+), not into a bore
                    broken = any(q[0] == 'cyl' and q[5] < math.radians(350) for q in run)
                    if flip:
                        q = sorted([(q[0], b - q[2], b - q[1], q[4], q[3]) for q in run], key=lambda q: q[1])
                        holes.append(Hole(p + d * b, -d, q, oa and ob, oa))
                    elif oa or ob:
                        holes.append(Hole(p + d * a, d, [(q[0], q[1] - a, q[2] - a, q[3], q[4]) for q in run], oa and ob, ob))
                    if oa or ob:
                        holes[-1].broken = broken
                run = []
            if s is not None:
                run.append(s)
    return holes, partial, other


def to_frame(shape, U, V, W, o):
    """the part turned so that U, V, W become x, y, z and o the origin"""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    from OCP.gp import gp_Trsf
    from build123d import Compound, Solid
    m = np.array([U, V, W], float)
    t = gp_Trsf()
    b = -m @ np.array(o, float)
    t.SetValues(*m[0], b[0], *m[1], b[1], *m[2], b[2])
    s = BRepBuilderAPI_Transform(shape.wrapped, t, True).Shape()
    so = Compound(s).solids()
    return (so[0] if len(so) == 1 else Compound(children=list(so))), m, b


def hlr(shape, N, X):
    """exact lines of a parallel view: (visible, hidden, smooth) lists of 2D polylines. N points at the viewer, X to the right"""
    from OCP.BRepLib import BRepLib
    from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
    from OCP.HLRAlgo import HLRAlgo_Projector
    from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
    from build123d import Compound
    h = HLRBRep_Algo()
    for s in shape.solids():
        h.Add(s.wrapped)
    h.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*map(float, N)), gp_Dir(*map(float, X)))))
    h.Update()
    h.Hide()
    q = HLRBRep_HLRToShape(h)

    def lines(*comps):
        out = []
        for c in comps:
            if c is None or c.IsNull():
                continue
            BRepLib.BuildCurves3d_s(c)
            for e in Compound(c).edges():
                out.append(poly(e))
        return [o for o in out if len(o) > 1 and np.ptp(o, axis=0).max() > 1e-3]
    return lines(q.VCompound(), q.OutLineVCompound()), merge(lines(q.HCompound(), q.OutLineHCompound())), lines(q.Rg1LineVCompound())


def merge(ls):
    """straight lines on top of each other become one"""
    out, ax = {}, {}
    for p in ls:
        d = np.ptp(p, axis=0)
        i = int(d[1] < 1e-3) if min(d) < 1e-3 else None                   # 1 = level line, 0 = upright line
        if i is None:
            out[tuple(np.round(np.sort(p[[0, -1]], axis=0), 2).ravel()) + (len(p), round(float(p[len(p) // 2].sum()), 2))] = p
        else:
            ax.setdefault((i, round(p[0][i], 2)), []).append(sorted((p[:, 1 - i].min(), p[:, 1 - i].max())))
    res = list(out.values())
    for (i, c), v in ax.items():
        v.sort()
        run = [v[0]]
        for a, b in v[1:]:
            if a <= run[-1][1] + 1e-3:
                run[-1][1] = max(run[-1][1], b)
            else:
                run.append([a, b])
        res += [np.array([(a, c), (b, c)] if i else [(c, a), (c, b)]) for a, b in run]
    return res


def poly(e):
    n = 2 if str(e.geom_type).endswith('LINE') and 'SP' not in str(e.geom_type) else max(8, min(60, int(e.length / .4)))
    return np.array([[p.X, p.Y, p.Z] for p in (e.position_at(i / (n - 1)) for i in range(n))])[:, :2]


def cut_faces(shape, axis, pos):
    """flat faces where the plane cuts the part"""
    from build123d import Face, Plane
    b = shape.bounding_box()
    c, s = b.center(), 3 * b.size.length + 10
    o = [c.X, c.Y, c.Z]
    o[axis] = pos
    z = [0, 0, 0]; z[axis] = 1
    pl = Plane(origin=tuple(o), z_dir=tuple(z))
    r = shape.intersect(Face.make_rect(s, s, pl))
    if r is None:
        return []
    r = r if isinstance(r, (list, tuple)) else [r]
    return [f for q in r for f in q.faces()]


def half(shape, axis, pos, keep_low):
    from build123d import Box, Pos
    b = shape.bounding_box()
    c, s = b.center(), 4 * b.size.length + 10
    o = [c.X, c.Y, c.Z]
    o[axis] = pos + (-s / 2 if keep_low else s / 2)
    r = shape.intersect(Pos(*o) * Box(s, s, s))
    from build123d import Compound
    r = r if isinstance(r, (list, tuple)) else [r]
    return Compound(children=[q for x in r for q in x.solids()])


class Loop:
    """closed contour of one slice as ordered segments: ('L', p, q) ('A', p, q, centre, r, sweep) ('S', points)"""

    def __init__(self, wire, outer):
        raw = []
        for e in wire.edges():
            g = str(e.geom_type).split('.')[-1]
            pts = poly(e)
            if g == 'LINE':
                raw.append(['L', pts[0], pts[-1]])
            elif g == 'CIRCLE':
                c = e.arc_center
                raw.append(['A', pts[0], pts[-1], np.array([c.X, c.Y]), e.radius, e.length / e.radius, pts])
            else:
                raw.append(['S', pts[0], pts[-1], pts])
        self.outer, self.circle = outer, None
        if all(s[0] == 'A' for s in raw) and all(np.linalg.norm(s[3] - raw[0][3]) < .01 and abs(s[4] - raw[0][4]) < .01 for s in raw) and sum(s[5] for s in raw) > 6.2:
            self.circle = (raw[0][3], raw[0][4])
        seq = [raw.pop(0)]
        while raw:
            end = seq[-1][2]
            i, fl = min(((i, k) for i in range(len(raw)) for k in (0, 1)), key=lambda q: np.linalg.norm(raw[q[0]][1 + q[1]] - end))
            s = raw.pop(i)
            seq.append(self._flip(s) if fl else s)
        self.seq = seq
        self.pts = np.vstack([s[-1] if s[0] in 'AS' else np.array([s[1], s[2]]) for s in seq])
        lo, hi = self.pts.min(0), self.pts.max(0)
        self.box = (*lo, *hi)
        self.len = sum(s[5] * s[4] if s[0] == 'A' else np.linalg.norm(np.diff(s[-1], axis=0), axis=1).sum() if s[0] == 'S' else np.linalg.norm(s[1] - s[2]) for s in seq)

    @staticmethod
    def _flip(s):
        s = list(s)
        s[1], s[2] = s[2], s[1]
        if s[0] in 'AS':
            s[-1] = s[-1][::-1]
        return s

    def same(self, o):
        return self.outer == o.outer and max(abs(a - b) for a, b in zip(self.box, o.box)) < .02 and abs(self.len - o.len) < .05

    def rect(self):
        """(size along x, along y) when all straight sides belong to one rectangle, corners may be round or relieved"""
        x, y = set(), set()
        for q in self.seq:
            if q[0] == 'S':
                return None
            if q[0] == 'L':
                d = abs(q[2] - q[1])
                if min(d) > .01:
                    return None
                (x if d[0] < d[1] else y).add(round(q[1][0 if d[0] < d[1] else 1], 3))
        x, y = ([v for v in sorted(k) if v - min(k) > .02 or v == min(k)] for k in (x, y))
        return (x[1] - x[0], y[1] - y[0]) if len(x) == len(y) == 2 else None

    def slot(self):
        """(centre, width, length over the ends, angle) when this is a long hole"""
        s = self.seq
        k = [q[0] for q in s]
        if len(s) == 4 and k.count('A') == 2 and k.count('L') == 2 and all(abs(q[5] - math.pi) < .02 for q in s if q[0] == 'A'):
            a, b = [q for q in s if q[0] == 'A']
            d = b[3] - a[3]
            return (a[3] + b[3]) / 2, 2 * a[4], np.linalg.norm(d) + 2 * a[4], math.degrees(math.atan2(d[1], d[0])) % 180
        return None


class Model:
    """a part in its drawing frame: x right, y up, z to the viewer of the main view. x = 0 left edge, y = 0 lower edge, z = 0 front face (round parts: x = y = 0 in the middle)"""

    def __init__(self, shape, opt):
        self.opt, self.warn = opt, []
        b = shape.bounding_box()
        lo, hi = np.array([b.min.X, b.min.Y, b.min.Z]), np.array([b.max.X, b.max.Y, b.max.Z])
        size = hi - lo
        inside = solid_test(shape)
        holes, _, outer = find_holes(shape, inside)
        # round part? biggest outside cylinder fills the box
        self.round = None
        for k, p, d, t0, t1, r0, r1, ang, _ in sorted((c for c in outer if c[0] == 'cyl'), key=lambda c: -c[5]):
            a = int(np.argmax(abs(d)))
            if abs(d[a]) > .9999 and all(abs(size[i] - 2 * r0) < .05 for i in range(3) if i != a):
                self.round = (a, p)
            break
        order = np.argsort(size)
        if opt.get('front'):
            ax = 'xyz'.index(opt['front'][-1])
        elif self.round:
            ax = self.round[0]
        elif size[order[0]] < .6 * size[order[1]]:
            ax = int(order[0])
        else:                                                             # a block: look along most of the holes
            n = [sum(h.r * h.length for h in holes if abs(h.d[i]) > .99) for i in range(3)]
            ax = int(np.argmax(np.array(n) + 1e-6 * (3 - order.argsort())))
        W = np.eye(3)[ax]
        if opt.get('front'):
            W = W * (-1 if opt['front'][0] == '-' else 1)
        else:                                                             # front = side with more to do
            n = sum((3 if len(h.segs) > 1 else 1) * (1 if h.d @ W < 0 else -1) for h in holes if abs(h.d @ W) > .99 and (not h.through or len(h.segs) > 1))
            for f in shape.faces():
                if str(f.geom_type).endswith('PLANE'):
                    m = f.normal_at(f.center())
                    m = np.array([m.X, m.Y, m.Z]) @ W
                    z = np.array([f.center().X, f.center().Y, f.center().Z]) @ W
                    if abs(m) > .999 and min(abs(z - lo @ W), abs(z - hi @ W)) > .05:
                        n += 2 if m > 0 else -2
            if n < 0 or (n == 0 and ax == 1):
                W = -W
        V = np.eye(3)[2 if ax != 2 else 1]
        U = np.cross(V, W)
        if abs(size @ V) > 1.5 * abs(size @ U):
            U, V = V, -U
        q = np.array([lo, hi])
        o = np.zeros(3)
        for e, k in ((U, 0), (V, 0), (W, 1)):
            v = q @ e
            o = o + e * (max(v) if k else min(v))
        if self.round:
            o = W * (o @ W) + self.round[1] - W * (self.round[1] @ W)
        self.ax, self.W, self.zero = ax, W, None
        self._measure(shape, U, V, W, o)
        out = [e[0] for e in self.loops if e[0].outer]
        if self.plate and not self.round and out:                         # a link without straight edges: count from its biggest hole
            flat = [any(q[0] == 'L' and abs(q[1][i] - self.lo[i]) < .02 and abs(q[2][i] - self.lo[i]) < .02 and np.linalg.norm(q[2] - q[1]) > 3 for L in out for q in L.seq) for i in (0, 1)]
            hz = [h for h in self.holes if abs(h.d[2]) > .999]
            if not any(flat) and hz:
                h = max(hz, key=lambda h: (round(h.rmax, 2), -h.p[0]))
                self._measure(shape, U, V, W, o + U * h.p[0] + V * h.p[1])
                self.zero = min((h for h in self.holes if abs(h.d[2]) > .999), key=lambda h: np.linalg.norm(h.p[:2]))

    def _measure(self, shape, U, V, W, o):
        self.src = shape
        self.shape, self.m, self.b = to_frame(shape, U, V, W, o)
        b = self.shape.bounding_box()
        self.lo, self.hi = np.array([b.min.X, b.min.Y, b.min.Z]), np.array([b.max.X, b.max.Y, b.max.Z])
        self.size = self.hi - self.lo
        self.T = self.size[2]
        self.inside = solid_test(self.shape)
        self.holes, self.partial, self.outer = find_holes(self.shape, self.inside)
        self.plate = bool(self.round) or self.T < .6 * min(self.size[:2])
        self._levels()
        self._loops()
        self._chamfers()

    def move_zero(self, p):
        """X0 Y0 goes to the hole whose axis is at p (drawing frame)"""
        o = -self.m.T @ self.b + self.m[0] * p[0] + self.m[1] * p[1]
        self._measure(self.src, *self.m, o)
        self.zero = min((h for h in self.holes if abs(h.d[2]) > .999), key=lambda h: np.linalg.norm(h.p[:2]))

    def wide(self, q):
        """'20 x 6.05 +0.05/0'"""
        return ' x '.join(f'{pos(v)} {self.tol_wide(v)}'.strip() for v in q)

    def tol_wide(self, v):
        return next((t for k, t in self.wtol.items() if abs(k - v) < .006), '')

    def side(self, d):
        """name of the face a direction INTO the material starts from"""
        for k, v in dict(front=(0, 0, -1), back=(0, 0, 1), right=(-1, 0, 0), left=(1, 0, 0), top=(0, -1, 0), bottom=(0, 1, 0)).items():
            if np.dot(d, v) > .999:
                return k
        return 'tilted'

    def _levels(self):
        self.floors, self.floor_size = [], []                             # (z, 'front' or 'back', shapely polygon), rectangle size or None
        import shapely.geometry as G
        zs = {round(self.lo[2], 3), round(self.hi[2], 3)}
        for f in self.shape.faces():
            if not str(f.geom_type).endswith('PLANE'):
                continue
            n = f.normal_at(f.center())
            if abs(n.Z) < .9999:
                continue
            z = f.center().Z
            if min(abs(z - self.lo[2]), abs(z - self.hi[2])) < .02:
                continue
            w = f.outer_wire()
            L = Loop(w, True)
            if L.circle and any(abs(abs(h.d[2]) - 1) < .001 and np.linalg.norm(h.p[:2] - L.circle[0]) < .02 for h in self.holes):
                if any(np.linalg.norm(h.p[:2] - L.circle[0]) < .02 and any(abs(s[3] - L.circle[1]) < .02 or abs(s[4] - L.circle[1]) < .02 for s in h.segs) for h in self.holes):
                    zs.add(round(z, 3)) if L.circle[1] > .15 * max(self.size[:2]) else None
                    continue
            pg = G.Polygon(L.pts, [Loop(q, False).pts for q in f.inner_wires() if q.edges()]).buffer(0)
            if any(abs(h.d[2]) > .999 and pg.within(G.Point(h.p[:2]).buffer(h.rmax + .05)) for h in self.holes):
                continue                                                  # bottom of a hole that is cut open at its side
            zs.add(round(z, 3))
            self.floors.append((z, 'front' if n.Z > 0 else 'back', pg))
            self.floor_size.append(L.rect())
        z = sorted(zs, reverse=True)
        self.levels = [z[0]] + [b for a, b in zip(z, z[1:]) if a - b > .01]

    def _loops(self):
        """contours that go through, pockets and steps, each once with its height range"""
        self.loops = []                                                   # [Loop, z top, z bottom]
        self.slices, self.above = [], {}
        solid = self.shape
        try:                                                              # holes in the edges are closed first, they are no contours
            from build123d import Plane, Solid
            for h in self.holes:
                if abs(h.d[2]) < .7:
                    solid = solid.fuse(*[Solid.make_cylinder(max(q[3], q[4]) + .001, q[2] - q[1], Plane(origin=tuple(h.p + h.d * q[1]), z_dir=tuple(h.d))) for q in h.segs if q[0] == 'cyl'])
                    solid = solid[0] if isinstance(solid, (list, tuple)) and len(solid) == 1 else solid
        except Exception:
            solid = self.shape
        for a, b in zip(self.levels, self.levels[1:]):
            if a - b < .12:
                continue
            side = [(h.p[2] - h.rmax, h.p[2] + h.rmax) for h in self.holes if abs(h.d[2]) < .7]
            zs = [a + (b - a) * k for k in (.5, .4, .6, .3, .7, .2, .8, .1, .9)]       # not through a hole in the edge
            z = next((z for z in zs if not any(q[0] < z < q[1] for q in side)), zs[0])
            fs = cut_faces(solid, 2, z)
            now = [Loop(f.outer_wire(), True) for f in fs] + [Loop(w, False) for f in fs for w in f.inner_wires() if w.edges()]
            self.slices.append((z, now))
            for L in now:
                for e in self.loops:
                    if e[0].same(L) and abs(e[2] - a) < .13:
                        e[2] = b
                        break
                else:
                    self.loops.append([L, a, b])

    def seen(self, e, g):
        """is this line of contour e visible from the front? No when it lies under material"""
        import shapely.geometry as G
        from shapely.ops import unary_union
        if e[1] not in self.above:
            self.above[e[1]] = unary_union([G.Polygon(o.pts, [i.pts for i in now if not i.outer and G.Polygon(o.pts).contains(G.Point(i.pts[0]))]).buffer(-.03) for z, now in self.slices if z > e[1] for o in now if o.outer])
        return not self.above[e[1]].covers(G.Point((g[1] + g[2]) / 2 if g[0] == 'L' else g[-1][len(g[-1]) // 2]))

    def _chamfers(self):
        """45 degree edges that do not belong to a hole: (size, side, place, length)"""
        self.chamf = []
        for f in self.shape.faces():
            if str(f.geom_type).endswith('PLANE'):
                n = f.normal_at(f.center())
                if abs(abs(n.Z) - math.sqrt(.5)) < .01:
                    q = f.bounding_box()
                    if q.size.Z < 3.1:
                        c = f.center()
                        self.chamf.append((round(q.size.Z, 2), 'front' if n.Z > 0 else 'back', (c.X, c.Y), max(e.length for e in f.edges())))
        for k, p, d, t0, t1, r0, r1, ang, _ in self.outer:
            if k == 'cone' and abs(d[2]) > .999 and abs(abs(r1 - r0) - (t1 - t0)) < .02 and t1 - t0 < 3.1:
                self.chamf.append((round(t1 - t0, 2), 'front' if (r0 > r1) == (d[2] > 0) else 'back', None, ang * max(r0, r1), (max(r0, r1) + min(r0, r1)) / 2, p[2] + (t0 + t1) / 2, np.linalg.norm(p[:2]) < .02))


def unsized(M):
    """warns about faces that get no number on the drawing: slopes, rounded edges, gear teeth, free curves"""
    out = []
    for f in M.shape.faces():
        g, c = str(f.geom_type).split('.')[-1], f.center()
        if g == 'PLANE':
            z = abs(f.normal_at(c).Z)
            bad = .001 < z < .9999 and not (abs(z - math.sqrt(.5)) < .01 and f.bounding_box().size.Z < 3.1)
        elif g == 'CYLINDER':
            p, d = _cyl(f)[1:3]
            bad = abs(d[2]) < .7 and not any(abs(h.d @ d) > .999 and np.linalg.norm(np.cross(h.p - p, d)) < .02 for h in M.holes)
        else:
            bad = g not in ('CONE', 'TORUS') or g == 'TORUS' and not M.round
        if bad:
            out.append(c)
    if out:
        c = out[0]
        M.warn.append(f'shape: {len(out)} sloped, rounded or curved face(s) have no numbers on the drawing, the first near ({fmt(c.X)}, {fmt(c.Y)}), {fmt(-c.Z)} below the front face. The STEP file has them. Add a note if their size matters')


# ============================================================================ threads, tolerances
def script_facts(make):
    """(thread names in the feature names, {diameter: tolerance}, rest of the "Tight:" text) from the part script"""
    m, fn = make.split('.')
    mod = importlib.import_module(m)
    f = getattr(mod, fn)
    src, seen, todo = '', set(), [f]
    while todo:
        g = todo.pop()
        if g in seen:
            continue
        seen.add(g)
        s = inspect.getsource(g)
        src += s
        for w in set(re.findall(r'\b(\w+)\(', s)):
            q = getattr(mod, w, None)
            if inspect.isfunction(q) and q.__module__ == mod.__name__:
                todo.append(q)
    names = re.findall(r"name=f?(?:'([^']*)'|\"([^\"]*)\")", src)
    th = {('M' + x) for a, b in names for x in re.findall(r'\bM(\d+(?:\.\d+)?)\b', a + b) if re.search(r'thread|tapped', a + b, re.I)}
    docs = '\n'.join(inspect.getdoc(g) or '' for g in seen)
    tol = {}
    size = re.compile(r'(?<![\d.+\-/])(\d+(?:\.\d+)?)\s*((?:\+/-|±)\s*0?\.\d+|[+\-]\s?0?\.?\d+(?:\.\d+)?\s*/\s*[+\-]?\s?\d*\.?\d+|\+0?\.\d+|[Hh][5-9]\b)')
    rest = []                                                             # what has no diameter in front of it: flat 0.05, +/-0.05 to the bore
    for t in re.findall(r'[Tt]ight:(.*)', docs):
        for c in re.split(r',|\. ', t):
            left = size.sub('', c)
            if re.search(r'\d', left) or not size.search(c):
                rest.append((c.strip(' .'), re.findall(r'(?<![\d.])0?\.\d+', left)))
        for d, v in size.findall(t):
            v = v.replace(' ', '').replace('+/-', '±')
            v = v + '/0' if re.fullmatch(r'\+0?\.\d+', v) else v
            if '/' in v:                                                  # bigger limit first
                a, b = sorted((re.sub(r'^[+-]0*\.?0*$', '0', q) for q in v.split('/')), key=float, reverse=True)
                v = f'{a}/{b}'
            tol[float(d)] = v
    return th, tol, rest


def tight_corners(M):
    """inside corners that a round cutter cannot make, or only a thin one. JLCCNC: radius = depth / 10 + 0.5"""
    sharp, thin = [], {}
    for L, a, b in M.loops:
        if L.circle:
            continue
        n, z, H = len(L.seq), (a + b) / 2, a - b
        air = lambda q: not M.inside((*q, z))
        for i, g in enumerate(L.seq):
            h = L.seq[(i + 1) % n]
            if g[0] == h[0] == 'L' and not _tangent(g, h):
                m = _dir(h, 0) - _dir(g, 1)
                if air(g[2] + m / np.linalg.norm(m) * .05) and not any(np.linalg.norm(g[2] - q) < .1 for q in sharp):
                    sharp.append(g[2])
            elif g[0] == 'A' and .05 < g[5] < 6 and g[4] < H / 10 + .49 and air(g[-1][len(g[-1]) // 2] + (g[3] - g[-1][len(g[-1]) // 2]) * .05):
                thin[round(g[4], 2)] = max(H, thin.get(round(g[4], 2), 0))
    at = lambda v: ', '.join(f'({fmt(q[0])}, {fmt(q[1])})' for q in v[:4]) + (' ...' if len(v) > 4 else '')
    if sharp:
        M.warn.append(f'corner: {len(sharp)} sharp inside corner(s) at {at(sharp)}. A round cutter leaves a radius there. Give it one, or a relief hole')
    for r, H in thin.items():
        M.warn.append(f'corner: inside radius {fmt(r)} is small for {fmt(H)} depth, JLCCNC suggests {fmt(H / 10 + .5)} or more. It costs extra')


def screws_in(A, part, M):
    """bought screws and pins of the table that sit in this part: (name, axis point, dir, from, to, why) in the drawing frame"""
    out = []
    try:
        P = A.place(A.T.OPENINGS[0])
    except Exception as e:
        M.warn.append(f'screws not checked, the table does not place its parts: {e}')
        return out
    mine = [f for _, _, p, f, _ in P if p == part]
    for _, _, p, f, _ in P:
        k = re.search(r'(?i)(?:^|[^a-z])(m\d+(?:\.\d+)?)[ _]?x[ _]?\d+', p) or re.search(r'(?i)dowel|\bpin[ _]\d', p)
        if not k or p == part:
            continue
        v, _ = A.mesh(p)
        z0, z1 = v[:, 2].min(), v[:, 2].max()
        for q in mine:
            m = np.array(matrix4(mul(inverse(q), f)))
            o, d = M.m @ m[:3, 3] + M.b, M.m @ m[:3, 2]
            c = o + d * (z0 + z1) / 2
            if np.all(c > M.lo - 40) and np.all(c < M.hi + 40):
                out.append((p, o, d, z0, z1, A.why(p, part) or ''))
    return out


def set_threads(A, part, M, opt):
    d = A.T.PARTS[part]
    names, tol = set(), {}
    if 'make' in d:
        try:
            names, tol, rest = script_facts(d['make'])
            said = ' '.join(opt.get('notes', ())) + opt.get('_said', '')
            rest = [c for c, v in rest if c and (not said or any(q not in said for q in v))]
            if rest:
                M.warn.append('the docstring also asks for "' + ', '.join(rest) + '", this is NOT on the drawing or not completely. Write it as notes=[...] in DRAW, in words of the drawing (front, back, X, Y)')
        except (OSError, TypeError, ImportError) as e:
            M.warn.append(f'part script not read: {e}')
    tol = {**tol, **{float(k): v for k, v in opt.get('tol', {}).items()}}
    field = {float(k): (v if isinstance(v, (tuple, list)) else (v, None)) for k, v in opt.get('threads', {}).items()}
    plain = [float(q) for q in opt.get('plain', ())]
    scr = screws_in(A, part, M)
    used_tol, used_names = set(), set()
    groups = {}
    for h in M.holes:
        groups.setdefault(h.key(), []).append(h)
    for hs in groups.values():
        h = hs[0]
        dia = 2 * h.r
        sit = []                                                          # (screw, tip depth below the opening, reason)
        for q in hs:
            for p, o, s, z0, z1, why in scr:
                if abs(s @ q.d) > .9999:
                    e = o - q.p
                    if np.linalg.norm(e - q.d * (e @ q.d)) < .15:
                        a, b = sorted(((o + s * z0 - q.p) @ q.d, (o + s * z1 - q.p) @ q.d))
                        if b > q.start + .3 and a < q.depth - .3:
                            sit.append((p, b, why, a))
        th = [(re.search(r'(?i)(m\d+(?:\.\d+)?)[ _]?x', p).group(1).upper(), p, b) for p, b, why, a in sit if 'thread' in why.lower() and re.search(r'(?i)m\d+(?:\.\d+)?[ _]?x', p)]
        th = [t for t in th if t[0] in TAP and dia < float(t[0][1:]) + .03]
        like = [n for n, (_, r) in TAP.items() if abs(r - dia) < .06]
        at = lambda v: f'{len(v)} x Ø{fmt(dia)} at ' + ', '.join(f'({fmt(q.p[0])}, {fmt(q.p[1])})' for q in v[:3]) + (' ...' if len(v) > 3 else '')
        where, cut = at(hs), [q for q in hs if q.broken]
        if cut and any(abs(h.d[i]) > .99 for i in range(3)):
            M.warn.append(f'hole {at(cut)}: its circle is not closed, it cuts the outline or another pocket. Meant?')
        got = depth = None
        f = next((v for k, v in field.items() if abs(k - dia) < .03), None)
        if f:
            got, depth = f
        elif any(abs(q - dia) < .03 for q in plain):
            pass
        elif like and like[0] in names:
            got = like[0]
        elif th:
            got = th[0][0]
            if not like:
                M.warn.append(f'THREAD {where}: {th[0][1]} has a thread here but the hole is not a tap drill ({got} needs Ø{TAP[got][1]}). Change the hole in the part script')
        elif like:
            M.warn.append(f'THREAD {where}: looks like the tap drill of {like[0]} but nothing says so. Add threads={{{fmt(dia)}: "{like[0]}"}} or plain=[{fmt(dia)}] to DRAW')
        if got:
            if got not in TAP:
                raise ValueError(f'thread {got} is not known, use one of {", ".join(TAP)}')
            for t in {t[0] for t in th} - {got}:
                M.warn.append(f'THREAD {where}: note says {got}, but a screw {t} sits in it')
            if like and got != like[0]:
                M.warn.append(f'THREAD {where}: note says {got}, but the hole is the tap drill of {like[0]}')
            used_names.add(got)
            n = float(got[1:])
            L = h.depth - h.start
            mx = math.floor((L - .5 * dia) * 4 + 1e-6) / 4
            if not h.through:
                if depth is None:
                    depth = min(mx, 3 * n)
                elif depth > L - .4 * dia:
                    M.warn.append(f'THREAD {where}: full thread {fmt(depth)} is too near the bottom of the {fmt(L)} deep drill hole, JLCCNC wants 0.5 x hole size free')
            if h.through and (depth or L) > 3 * n + .01:
                M.warn.append(f'thread {where}: {got} is {fmt(depth or L)} long, more than 3 x its size. JLCCNC: 3 x at most. Give the depth: threads={{{fmt(dia)}: ("{got}", {fmt(3 * n)})}}')
            if not h.through and L < 1.5 * dia:
                M.warn.append(f'thread {where}: drill hole only {fmt(L)} deep, JLCCNC finds blind threads from {fmt(1.5 * dia)} on')
            tip = max((b - h.start for _, _, b in th), default=0)
            if depth and tip > depth + .05:
                M.warn.append(f'thread {where}: screw {max(th, key=lambda t: t[2])[1]} goes {fmt(tip)} deep, but only {fmt(depth)} is full thread (drill hole {fmt(L)}). Drill deeper, go through, or take a shorter screw')
            if th and min(tip, 99 if h.through and not depth else depth) < 1.2 * n:
                M.warn.append(f'thread {where}: only {fmt(min(tip, 99 if h.through and not depth else depth))} mm of thread is used by {th[0][1]}, that is short for {got}')
        pins = [s for s in sit if re.search(r'(?i)dowel|pin', s[0])]
        t = next((v for k, v in tol.items() if abs(k - dia) < .006), '')
        if pins and got:
            M.warn.append(f'THREAD {where}: gets a thread {got}, but the pin {pins[0][0]} sits in it. Use another diameter or write DRAW')
        if t and not got:
            used_tol.add(dia)
        elif pins and not got:
            fit = pins[0][2].lower()
            t = 'H7' if 'press' in fit else '+0.06/+0.02' if 'slid' in fit else ''
            M.warn.append(f'pin {where}: {pins[0][0]} ({pins[0][2] or "no reason in FITS"}), no tolerance given, the drawing says {t or "nothing"}')
        wide = {round(2 * s[3], 2): v for s in h.segs if s[0] == 'cyl' and s[3] > h.r + 1e-3 for k, v in tol.items() if abs(k - 2 * s[3]) < .006}
        used_tol |= set(wide)
        for q in hs:
            q.thread = (got, depth) if got else None
            q.tol, q.wide_tol = ('' if got else t), wide
    for k in {q.key() for q in M.holes if q.tol}:
        hs = [q for q in M.holes if q.key() == k]
        far = max(np.linalg.norm(q.p - hs[0].p) for q in hs)
        if far > .1 and not re.search(r'(?i)distance|position|apart', ' '.join(opt.get('notes', ()))) and not any(abs(k - 2 * hs[0].r) < .006 for k in opt.get('_placed', ())):
            M.warn.append(f'distance: the {len(hs)} x Ø{fmt(2 * hs[0].r)} {hs[0].tol} holes have a tight size, but their distance {fmt(far)} is only good to +/-{.1 if far <= 6 else .2 if far <= 30 else .3 if far <= 120 else .5} (ISO 2768-m). '
                          'If pins connect them to another part, add a note with the distance and its tolerance')
    for k in [k for k in list(field) + plain if not any(abs(k - 2 * h.r) < .03 for h in M.holes)]:
        M.warn.append(f'THREAD DRAW speaks of a hole Ø{fmt(k)}, but the part has none. Holes: ' + ', '.join(sorted({'Ø' + fmt(2 * h.r) for h in M.holes})))
    for n in names - used_names:
        M.warn.append(f'THREAD the part script names a feature with thread {n}, but no hole has its tap drill size (Ø{TAP.get(n, (0, "?"))[1]})')
    M.tol = tol
    M.shaft = {}                                                          # outside diameters of a round part
    if M.round:
        for k, p, dd, t0, t1, r0, r1, ang, _ in M.outer:
            if k == 'cyl' and np.linalg.norm(p[:2]) < .02 and abs(dd[2]) > .999:
                t = next((v for q, v in tol.items() if abs(q - 2 * r0) < .006), '')
                M.shaft.setdefault(round(2 * r0, 2), [t, t0, t1])
                if t:
                    used_tol.add(round(2 * r0, 2))
    M.widths = [v for q in M.floor_size if q for v in q]                   # sizes of pockets, windows and slots can have a tolerance too
    for L, a, b in M.loops:
        q = None if L.outer or L.circle else L.slot()
        M.widths += [q[1]] if q else (L.rect() or []) if not L.outer and a > M.hi[2] - .13 and b < M.lo[2] + .13 else []
    M.wtol = {k: v for k, v in tol.items() if not any(abs(k - u) < .006 for u in used_tol) and any(abs(k - w) < .006 for w in M.widths)}
    used_tol |= set(M.wtol)
    for q in tol:
        if not any(abs(q - u) < .006 for u in used_tol):
            M.warn.append(f'tolerance {fmt(q)} {tol[q]} is given, but no hole, round shape, slot or pocket has this size, so it is NOT on the drawing')


# ============================================================================ paper
SHEETS = {'A3': (420.0, 297.0), 'A4': (297.0, 210.0)}
FONT = None
_W = {}


def us(s):
    """US spelling for everything on paper and in machining.csv, however the tables of a gripper spell it. File names stay as they are"""
    if re.search(r'\.(step|pdf|dxf|stl|3mf)\b', s):
        return ''.join(q if '.' in q[1:-1] or not q.strip() else us(q) for q in re.split(r'(\s+)', s))
    for a, b in (('luminium', 'luminum'), ('nodis', 'nodiz'), ('entring', 'entering'), ('centre', 'center'), ('Centre', 'Center'), ('colour', 'color'), ('Colour', 'Color'), ('grey', 'gray'), ('Grey', 'Gray')):
        s = s.replace(a, b)
    return s


def text_width(s, h):
    if s not in _W:
        from matplotlib.font_manager import findfont, get_font
        f = get_font(findfont(FONT))
        f.set_size(100, 72)
        f.set_text(s)
        _W[s] = f.get_width_height()[0] / 64 / 10                         # for size 10
    return _W[s] * h / 7.16                                               # h = height of capitals in mm


class Sheet:
    """collects lines and texts in paper millimetres, remembers what is covered"""
    G = .5
    angles = 16                                                           # directions that label() tries

    def __init__(self, size):
        self.w, self.h = SHEETS[size]
        self.size = size
        self.lines, self.texts, self.fills, self.views = [], [], [], []       # views: their boxes on paper, nothing else goes inside
        n = (int(self.h / self.G) + 2, int(self.w / self.G) + 2)
        self.occ, self.txt = np.zeros(n, np.int16), np.zeros(n, np.int16)

    def line(self, pts, lw=.25, c='k', dash=None, mark=True, z=2):
        pts = np.asarray(pts, float)
        self.lines.append((pts, lw, c, dash, z))
        if mark:
            for a, b in zip(pts[:-1], pts[1:]):
                n = max(2, int(np.linalg.norm(b - a) / .35) + 1)
                q = (a + (b - a) * np.linspace(0, 1, n)[:, None]) / self.G
                i = np.clip(q.astype(int), 0, [self.occ.shape[1] - 1, self.occ.shape[0] - 1])
                self.occ[i[:, 1], i[:, 0]] = 1

    def fill(self, poly, c='k'):
        self.fills.append((np.asarray(poly, float), c))

    def _cells(self, b):
        g = self.G
        return slice(max(0, int(b[1] / g)), max(0, int(math.ceil(b[3] / g)))), slice(max(0, int(b[0] / g)), max(0, int(math.ceil(b[2] / g))))

    def text(self, x, y, s, h=2.5, ha='left', va='bottom', rot=0, bold=False, c='k', mark=True):
        s = us(s)
        self.texts.append((x, y, s, h, ha, va, rot, bold, c))
        b = self.box(x, y, s, h, ha, va, rot)
        if mark:
            self.txt[self._cells(b)] = 1
        return b

    @staticmethod
    def box(x, y, s, h, ha='left', va='bottom', rot=0):
        w, t = text_width(s, h) * 1.03, h
        if rot:
            w, t = t, w
            dx = {'left': 0, 'center': -w / 2, 'right': -w}[ha]
        else:
            dx = {'left': 0, 'center': -w / 2, 'right': -w}[ha]
        dy = {'bottom': 0, 'center': -t / 2, 'top': -t}[va]
        return x + dx - .4, y + dy - .5, x + dx + w + .4, y + dy + t + .5

    def cost(self, b):
        if b[0] < 11 or b[1] < 11 or b[2] > self.w - 11 or b[3] > self.h - 11:
            return 1e6
        c = self._cells(b)
        return 2000 * int(self.txt[c].any()) + 7 * int(self.occ[c].sum())

    def free(self, w, h, area, step=3, corner=(0, 1)):
        """lower left corner of an empty box inside area, nearest to the wanted corner, or None"""
        full = ((self.occ + self.txt) > 0).astype(np.int32)
        for b in self.views:
            full[self._cells(b)] = 1
        S = np.pad(full.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        best = None
        for x in np.arange(area[0], area[2] - w + .01, step):
            for y in np.arange(area[1], area[3] - h + .01, step):
                a, b, c, d = int(x / .5), int(y / .5), int((x + w) / .5), int((y + h) / .5)
                if S[d, c] - S[b, c] - S[d, a] + S[b, a] == 0:
                    k = abs(x - (area[2] - w if corner[0] else area[0])) + abs(y - (area[3] - h if corner[1] else area[1]))
                    if best is None or k < best[0]:
                        best = (k, x, y)
        return best and best[1:]

    def label(self, s, at, r=0.0, h=2.5, leader=True, bold=False, arrow=True, force=False, others=()):
        """text near a point, where it covers least and is nearer to its own hole than to others [(place, radius), ...]. Longer ways get a leader line"""
        at = np.asarray(at, float)
        best = None
        w = text_width(s, h) * 1.03
        for dist in ((4, 5.5, 7.5, 10, 14, 19, 26, 36) if force else (.8, 2, 3.5, 5.5, 8, 11, 15, 20, 27, 36)):
            for k in range(self.angles):
                a = 2 * math.pi / self.angles * k + math.pi / 4
                u = np.array([math.cos(a), math.sin(a)])
                p = at + u * (r + dist)
                x0 = p[0] - (w if u[0] < -.3 else w / 2 if abs(u[0]) <= .3 else 0)
                y0 = p[1] - (h if u[1] < -.3 else h / 2 if abs(u[1]) <= .3 else 0)
                b = (x0 - .4, y0 - .5, x0 + w + .4, y0 + h + .5)
                c = self.cost(b) + 1.2 * dist + (3 if dist >= 3.5 else 0)
                own = np.linalg.norm(self._to_box(b, at) - at) - r
                near = min((np.linalg.norm(self._to_box(b, o) - o) - q for o, q in others), default=99)
                c += 0 if near > 2 * max(own, 0) + .8 else 150 if dist < 3.5 else 40
                if dist >= 3.5 or force:
                    q = at + u * r
                    e = self._to_box(b, q)
                    n = max(2, int(np.linalg.norm(e - q) / .4))
                    i = ((q + (e - q) * np.linspace(0, 1, n)[:, None]) / self.G).astype(int)
                    i = np.clip(i, 0, [self.occ.shape[1] - 1, self.occ.shape[0] - 1])
                    c += 300 * int(self.txt[i[1:-1, 1], i[1:-1, 0]].any()) + .5 * int(self.occ[i[:, 1], i[:, 0]].sum())
                if best is None or c < best[0]:
                    best = (c, b, u, dist)
            if best[0] < 1.2 * dist:
                break
        c, b, u, dist = best
        self.text(b[0] + .4, b[1] + .5, s, h, bold=bold)
        if leader and (dist >= 3.5 or force):
            q = at + u * r
            e = self._to_box(b, q)
            self.line([q, e], .13)
            if arrow and np.linalg.norm(e - q) > 2:
                self.arrow(q, (q - e) / np.linalg.norm(q - e), 1.8)
        return c

    @staticmethod
    def _to_box(b, q):
        return np.array([min(max(q[0], b[0]), b[2]), min(max(q[1], b[1]), b[3])])

    def arrow(self, tip, d, L=2.2):
        d = np.asarray(d, float)
        n = np.array([-d[1], d[0]])
        tip = np.asarray(tip, float)
        self.fill([tip, tip - d * L + n * L * .17, tip - d * L - n * L * .17])

    def dim(self, a, b, y, s, vertical=False, h=2.5, ext=None):
        """dimension line from a to b at height y (or at x = y when vertical). ext = where the extension lines start"""
        f = (lambda p, q: (q, p)) if vertical else (lambda p, q: (p, q))
        if ext is not None:
            for v in (a, b):
                self.line([f(v, ext + math.copysign(1, y - ext)), f(v, y + math.copysign(1.5, y - ext))], .13)
        short = b - a < text_width(s, h) + 6
        self.line([f(a - (6 if short else 0), y), f(b + (6 + (text_width(s, h) + 1 if short else 0) if short else 0), y)], .13)
        o = -1 if short else 1
        self.arrow(f(a, y), f(-1 * o, 0)); self.arrow(f(b, y), f(1 * o, 0))
        if short:
            q = b + 6.5
            return self.text(y - .8, q, s, h, 'right', 'bottom', 90) if vertical else self.text(q, y + .8, s, h)
        return self.text(y - .8, (a + b) / 2, s, h, 'right', 'center', 90) if vertical else self.text((a + b) / 2, y + .8, s, h, 'center')

    def overlaps(self):
        """texts that lie on each other or outside the frame"""
        b = [(self.box(*t[:7]), t[2]) for t in self.texts if t[2].strip()]
        cut = lambda p, q: min(p[2], q[2]) - max(p[0], q[0]) > 1.0 and min(p[3], q[3]) - max(p[1], q[1]) > 1.2
        return [f'"{b[i][1]}" / "{b[j][1]}"' for i in range(len(b)) for j in range(i) if cut(b[i][0], b[j][0])] + [f'"{t}" / frame' for q, t in b if q[0] < 9.5 or q[1] < 9.5 or q[2] > self.w - 9.5 or q[3] > self.h - 9.5]

    def page(self, pdf):
        import matplotlib.pyplot as plt
        from matplotlib.collections import LineCollection
        fig = plt.figure(figsize=(self.w / 25.4, self.h / 25.4))
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, self.w); ax.set_ylim(0, self.h); ax.axis('off')
        k = 72 / 25.4
        by = {}
        for p, lw, c, dash, z in self.lines:
            by.setdefault((lw, c, dash, z), []).append(p)
        for (lw, c, dash, z), v in by.items():
            ax.add_collection(LineCollection(v, linewidths=lw * k, colors=c, linestyles=(0, tuple(q / lw for q in dash)) if dash else 'solid', capstyle='butt' if dash else 'round', zorder=z))
        for p, c in self.fills:
            ax.fill(p[:, 0], p[:, 1], c, lw=0, zorder=4)
        for x, y, s, h, ha, va, rot, bold, c in self.texts:
            b = self.box(x, y, s, h, ha, va, rot)
            fp = FONT.copy(); fp.set_size(h * k * 10 / 7.16)
            if bold:
                fp.set_weight('bold')
            if rot:                                                       # baseline to the right of the box
                ax.text(b[2] - .4, b[1] + .5, s, fontproperties=fp, rotation=90, ha='right', va='bottom', color=c, zorder=6)
            else:
                ax.text(b[0] + .4, b[1] + .5, s, fontproperties=fp, ha='left', va='baseline', color=c, zorder=6)
        pdf.savefig(fig)
        plt.close(fig)


# view directions: (to the viewer, right on paper). Up = viewer x right
VIEWS = dict(front=((0, 0, 1), (1, 0, 0)), back=((0, 0, -1), (-1, 0, 0)), right=((1, 0, 0), (0, 0, -1)), left=((-1, 0, 0), (0, 0, 1)), top=((0, 1, 0), (1, 0, 0)), bottom=((0, -1, 0), (1, 0, 0)))
TITLE = dict(front='FRONT', back='BACK, seen from behind', right='RIGHT SIDE', left='LEFT SIDE', top='TOP', bottom='BOTTOM')


class View:
    def __init__(self, M, name, shape=None, dirs=None):
        self.name, self.M = name, M
        N, X = dirs or VIEWS[name]
        self.N, self.X = np.array(N, float), np.array(X, float)
        self.Y = np.cross(self.N, self.X)
        self.vis, self.hid, self.smooth = hlr(shape or M.shape, N, X)
        p = np.vstack(self.vis)
        self.lo, self.hi = p.min(0), p.max(0)
        self.s, self.o = 1.0, np.zeros(2)

    def place(self, x, y, s):
        """lower left corner of the view on paper"""
        self.s, self.o = s, np.array([x, y]) - self.lo * s

    @property
    def wh(self):
        return (self.hi - self.lo)

    def at(self, p):
        p = np.asarray(p, float)
        return self.o + self.s * np.array([p @ self.X, p @ self.Y])

    def uv(self, q):
        return self.o + self.s * np.asarray(q, float)

    def paper(self):
        return (*self.uv(self.lo), *self.uv(self.hi))

    def draw(self, S, hidden=True):
        for q in self.smooth:
            S.line(self.uv(q), .13, '.45')
        if hidden:
            for q in self.hid:
                S.line(self.uv(q), .18, '.25', (1.8, .9), z=1)
        for q in self.vis:
            S.line(self.uv(q), .5, z=3)


def hatch(S, V, polys, step=2.2):
    import shapely.geometry as G
    from shapely.ops import unary_union
    u = unary_union(polys)
    x0, y0, x1, y1 = u.bounds
    for c in np.arange(x0 - (y1 - y0), x1, step):
        q = u.intersection(G.LineString([(c, y0), (c + y1 - y0, y1)]))
        for g in getattr(q, 'geoms', [q]):
            if g.geom_type == 'LineString' and g.length > .05:
                S.line(np.array(g.coords), .13, '.3', mark=False)


def pg_point(pts):
    import shapely.geometry as G
    p = G.Polygon(pts).buffer(0).representative_point()
    return p.x, p.y


def spread(vals, lo, hi, gap):
    """places as near as possible to the wanted ones, at least gap apart"""
    v = sorted(vals)
    n = len(v)
    if not n:
        return {}
    if n > 1 and (hi - lo) < gap * (n - 1):
        m = (lo + hi) / 2
        lo, hi = m - gap * (n - 1) / 2, m + gap * (n - 1) / 2
    p = list(v)
    for _ in range(400):
        ok = True
        for i in range(n - 1):
            d = gap - (p[i + 1] - p[i])
            if d > 1e-3:
                p[i] -= d / 2; p[i + 1] += d / 2; ok = False
        sh = max(0, lo - p[0]); p[0] += sh
        sh = max(0, p[-1] - hi); p[-1] -= sh
        if ok:
            break
    return dict(zip(v, p))


def contour_facts(M, loops, front, slot_arcs):
    """what the contours need on paper: x values, y values, radii, corner points, arc centres, slots.  values = {value: point where it starts}"""
    xs, ys, radii, corners, centres = {}, {}, {}, [], []
    holes = [h for h in M.holes if abs(h.d[2]) > .999]
    for lo in loops:
        L = lo[0]
        if L.circle or L.slot():
            continue
        s = L.seq
        n = len(s)
        tang = lambda a, b: _tangent(a, b)
        for i, g in enumerate(s):
            a, b = s[i - 1], s[(i + 1) % n]
            if M.seen(lo, g) != front or any(q[0] == 'A' and any(np.linalg.norm(c - q[3]) < .02 and abs(r - q[4]) < .02 for c, r in slot_arcs) for q in ([q for q, t in ((a, tang(a, g)), (b, tang(g, b))) if t] if g[0] == 'L' else (g,))):
                continue                                                  # hidden here, or part of a slot, that is in the hole table
            if g[0] == 'L':
                d = g[2] - g[1]
                l = np.linalg.norm(d)
                if abs(d[0]) < .002 * l + 1e-4:
                    k = round((g[1][0] + g[2][0]) / 2, 3) + 0.0
                    p = min(g[1], g[2], key=lambda q: q[1])
                    if k not in xs or p[1] < xs[k][1]:
                        xs[k] = p
                elif abs(d[1]) < .002 * l + 1e-4:
                    k = round((g[1][1] + g[2][1]) / 2, 3) + 0.0
                    p = min(g[1], g[2], key=lambda q: q[0])
                    if k not in ys or p[0] < ys[k][0]:
                        ys[k] = p
            elif g[0] == 'A':
                r = round(g[4], 2)
                if M.round and np.linalg.norm(g[3]) < .02:
                    continue                                              # a turned step, the side view has it
                own = next((h for h in holes if np.linalg.norm(h.p[:2] - g[3]) < .05), None)
                if own and any(abs(q[3] - r) < .02 for q in own.segs):
                    continue                                              # the hole itself, open at its side
                radii.setdefault((r, bool(own)), []).append(g)
                fil = a[0] == 'L' and b[0] == 'L' and g[5] < math.radians(170) and tang(a, g) and tang(g, b)
                if not fil and not own and not (a[0] == 'A' or b[0] == 'A') or g[5] > math.radians(170) and not own:
                    if not any(np.linalg.norm(c[0] - g[3]) < .02 and abs(c[1] - r) < .02 for c in centres):
                        centres.append((g[3], r))
            # corner points of sloped lines
            if g[0] == 'L':
                q, pt = b, None
                if b[0] == 'L':
                    pt = g[2]
                elif b[0] == 'A' and b[5] < math.radians(170):
                    c = s[(i + 2) % n]
                    if any(np.linalg.norm(h.p[:2] - b[3]) < .05 for h in holes):
                        pass                                              # round a hole, needs no corner
                    elif c[0] == 'L' and tang(g, b) and tang(b, c):
                        pt, q = _cross(g, c), c
                    elif not tang(g, b):
                        pt = g[2]
                if pt is not None and q[0] == 'L' and (_slope(g) or _slope(q)) and not any(np.linalg.norm(pt - c) < .02 for c in corners):
                    corners.append(np.asarray(pt))
    return xs, ys, radii, corners, centres


def _slope(g):
    d = abs(g[2] - g[1])
    return min(d) > .002 * np.linalg.norm(d) + 1e-4


def _dir(g, end):
    if g[0] == 'L':
        d = g[2] - g[1]
    else:
        p = g[-1]
        d = p[-1] - p[-2] if end else p[1] - p[0]
        if g[0] == 'A':                                                   # exact tangent
            q = g[2] if end else g[1]
            r = q - g[3]
            t = np.array([-r[1], r[0]])
            d = t if t @ d > 0 else -t
    return d / (np.linalg.norm(d) or 1)


def _tangent(a, b):
    return _dir(a, 1) @ _dir(b, 0) > .9995


def _cross(a, b):
    d, e = a[2] - a[1], b[2] - b[1]
    m = np.array([d, -e]).T
    t = np.linalg.solve(m, b[1] - a[1])
    return a[1] + d * t[0]


def wrap(s, h, w):
    out, cur = [], ''
    for q in s.split(' '):
        if cur and text_width(cur + ' ' + q, h) * 1.03 + .8 > w:
            out.append(cur); cur = q
        else:
            cur = (cur + ' ' + q).strip()
    return out + [cur]


# ============================================================================ the drawing of one part
class Drawing:
    def __init__(self, A, part, opt, qty):
        self.A, self.part, self.opt, self.qty = A, part, opt, qty
        self.M = M = Model(A.shape(part), opt)
        self.sch = None
        if opt.get('gdt'):
            opt = self.opt = self._gdt(opt)
        set_threads(A, part, M, opt)
        if opt.get('gdt'):
            self.sch = gdt.Scheme(opt['gdt'], gdt.Finder(M.shape, M.m, M.b), self._tol, self._thread)
            M.warn[:] = [w for w in M.warn if not ('NOT on the drawing' in w and any(b.text and b.feat.of_size and w.startswith(f'tolerance {fmt(b.feat.size)} ') for b in self.sch.blocks))] + self.sch.warn
        if M.plate:
            tight_corners(M)
        unsized(M)
        self.warn = M.warn
        self.flat = M.T < .6 * min(M.size[:2])                            # gets a DXF
        self._letters()
        self.b_loops = [e for e in M.loops if not all(M.seen(e, g) for g in e[0].seq)]        # these need the back view
        import shapely.geometry as G
        ring = lambda L: M.round and L.circle and np.linalg.norm(L.circle[0]) < .02            # steps of a turned part, the side view has them
        self.need_back = any(not ring(e[0]) for e in self.b_loops) or any(s == 'back' and not (M.round and not q.contains(G.Point(0, 0)) and q.area > 0) for _, s, q in M.floors) or any(h.d[2] > .99 and (not h.through or len(h.segs) > 1) for h in M.holes)
        self._section_place()

    STATUS = STATUS

    def material(self):
        d = self.A.T.PARTS[self.part]
        return self.opt.get('material') or MATERIAL.get(d.get('mat'), d.get('mat', '?'))

    def _gdt(self, opt):
        """reads the entry once: zero point at a datum hole, limits of sizes into the hole table"""
        M, g = self.M, opt['gdt']
        F = gdt.Finder(M.shape, M.m, M.b)
        s = gdt.Scheme(g, F)
        z = g.get('zero', 'auto')
        if z and z != 'auto' and any(q not in s.letters for q in z):
            raise gdt.GdtError(f'zero={z!r} is not a datum letter')
        wide = {l: f.members[0] for l, f, q in s.datums if z and z != 'auto' and l in z and f.kind == 'width'}
        if wide and not M.round:                                          # middle planes: each one gives X0 or Y0, the other one stays at the edge
            p, M.zero_wide = np.zeros(3), {}
            for l, m in wide.items():
                i = int(np.argmax(np.abs(m['d'])))
                if i > 1 or abs(m['d'][i]) < .999:
                    raise gdt.GdtError(f'zero={z!r}: datum {l} is not level or upright in the front view')
                p[i], M.zero_wide[i] = m['p'][i], l
            M.move_zero(p)
            M.zero = None
        elif z and not M.round:
            can = [(l, f) for l, f, q in s.datums if (z == 'auto' or l == z) and f.kind == 'cyl' and f.members[0]['internal'] and abs(f.members[0]['d'][2]) > .999]
            if can:
                M.move_zero(can[0][1].point())
                M.zero_datum = can[0][0]
            elif z != 'auto':
                raise gdt.GdtError(f'zero={z!r}: this datum is no hole that one looks into from the front')
        tol = {**s.tols, **{float(k): v for k, v in opt.get('tol', {}).items()}}
        for k, v in s.tols.items():
            if tol[k] != v:
                M.warn.append(f'GDT size {pos(k)}: gdt says {v}, tol says {tol[k]}')
        return {**opt, 'tol': tol, '_said': ' ' + ' '.join(f'{q.zone:g}' for r in s.rows for q in [r] + r.lower) + ' ' + ' '.join(s.tols.values()),
                '_placed': [b.feat.size for b in s.blocks if b.feat.of_size and any(r.char == 'position' for r in b.rows)]}

    def _tol(self, d):
        return next((v for k, v in self.M.tol.items() if abs(k - d) < .006), '')

    def _hole_of(self, m):
        """hole of the table that belongs to a round member of a feature"""
        if m.get('d') is None or 'r' not in m:
            return None
        q = [h for h in self.M.holes if abs(h.d @ m['d']) > .9999 and np.linalg.norm(np.cross(h.p - m['o'], m['d'])) < .03 and any(abs(s[3] - m['r']) < .02 for s in h.segs)
             and m['t0'] - .1 < (h.p + h.d * h.length / 2) @ m['d'] + (h.length / 2 + .1) and m['t1'] + .1 > (h.p + h.d * h.length / 2) @ m['d'] - (h.length / 2 + .1)]
        return q[0] if q else None

    def _thread(self, f):
        if f.kind != 'cyl':
            return None
        h = self._hole_of(f.members[0])
        return f'{h.thread[0]} x {TAP[h.thread[0]][0]:g} - 6H' if h and h.thread and abs(h.r - f.members[0]['r']) < .02 else None

    def _basic_ids(self):
        """names in the table of positions whose numbers are exact, because a frame or a datum gives the tolerance"""
        out = set()
        for b in self.sch.blocks if self.sch else ():
            if not (b.letters or any(r.char == 'position' for r in b.rows)):
                continue
            for m in b.feat.members:
                h = self._hole_of(m) if b.feat.kind == 'cyl' else None
                if h:
                    out.add(h.id)
                for k, e, _, _ in self.slots:
                    out |= {k if len(e) == 1 else f'{k}{i + 1}' for i, (c, _) in enumerate(e) if b.feat.kind == 'width' and np.linalg.norm(c - m['p'][:2]) < .1}
        return out

    def _z_datum(self):
        """(letter, z) of the first datum when it is a flat face square to the main view, else None"""
        if not self.sch or not self.sch.flags:
            return None
        l, f, _ = self.sch.flags[0]
        n = f.members[0]['n']
        return (l, float(f.members[0]['c'][2])) if l == self.sch.datums[0][0] and n is not None and abs(n[2]) > .999 else None

    def _letters(self):
        M = self.M
        g = {}
        for h in M.holes:
            sd = M.side(h.d)
            at = {'front': M.hi[2] - h.p[2], 'back': h.p[2] - M.lo[2], 'top': M.hi[1] - h.p[1], 'bottom': h.p[1] - M.lo[1], 'right': M.hi[0] - h.p[0], 'left': h.p[0] - M.lo[0]}.get(sd, 0)
            h.words = h.text(at)
            g.setdefault((h.words, sd), []).append(h)
        face = dict(front=0, back=1, top=2, bottom=3, right=4, left=5, tilted=6)
        rows = sorted(g.values(), key=lambda v: (face[M.side(v[0].d)], -v[0].rmax if len(v) == 1 else 0, -len(v)))
        self.groups = []                                                  # (letter, [holes], side, text)
        no = self.sch.letters if self.sch else ()                         # a hole and a datum must not have the same letter
        abc = iter([c for c in 'ABCDEFGHJKLMNQRTUVWXYZ' if c not in no] + ['A' + c for c in 'ABCDEFGHJKLMNQRTUVWXYZ'])         # no I, O, S (section) and P (points of the contour)
        for v in rows:
            h = v[0]
            sd = M.side(h.d)
            v.sort(key=lambda q: (round(q.p[0], 1), round(q.p[1], 1), -q.p[2]))
            k = next(abc)
            for i, q in enumerate(v):
                q.id = k if len(v) == 1 else f'{k}{i + 1}'
            t = h.words
            c = [np.linalg.norm(q.p[:2]) for q in v]
            if M.round and len(v) > 1 and c[0] > 1 and np.ptp(c) < .02 and abs(h.d[2]) > .99:
                w = np.sort([math.atan2(q.p[1], q.p[0]) for q in v])
                w = np.diff(np.append(w, w[0] + 2 * math.pi))
                t += f'. On a circle Ø{fmt(2 * c[0])}' + (', evenly spaced' if np.ptp(w) < .002 else '')
            self.groups.append([k, v, sd, t])
            if sd == 'tilted':
                self.warn.append(f'hole {k} is tilted, no view looks straight into it. Check the drawing')
        by, self.slots, self.slot_arcs = [], [], []                       # slots with the same middle belong together
        for L, a, b in M.loops:
            q = L.slot()
            if q and not L.outer:
                e = next((e for e in by if np.linalg.norm(e[0] - q[0]) < .03), None)
                if e is None:
                    e = [q[0], []]
                    by.append(e)
                e[1].append((q[1], q[2], q[3], a, b, L))
                self.slot_arcs += [(g[3], g[4]) for g in L.seq if g[0] == 'A']
        kinds = {}
        for c, v in by:
            v.sort(key=lambda q: q[0])
            w, l, ang, a, b, L = v[0]
            z0, z1 = min(q[4] for q in v), max(q[3] for q in v)
            up, down = not M.inside((*c, z1 + .05)), not M.inside((*c, z0 - .05))
            t = f'Slot {self.M.wide((w,))} wide x {fmt(l)} long over the ends, ' + ('along X' if ang < .2 or ang > 179.8 else 'along Y' if abs(ang - 90) < .2 else f'turned {fmt(ang, 1)}° from X')
            t += ', through' if up and down else f', {fmt(M.hi[2] - z0)} deep from the front' if up else f', {fmt(z1 - M.lo[2])} deep from the BACK'
            for q in v[1:]:
                fr = q[3] > a
                t += f', counterbore slot {fmt(q[0])} x {fmt(q[1])}, {fmt(M.hi[2] - q[4] if fr else q[3] - M.lo[2])} deep from the {"front" if fr else "BACK"}'
            kinds.setdefault((t, 'front' if up else 'back'), []).append((c, v[-1]))
        for (t, sd), v in kinds.items():
            self.slots.append((next(abc), sorted(v, key=lambda q: (round(q[0][0], 1), q[0][1])), t, sd))

    def _section_place(self):
        """straight cut through as many interesting holes and pockets as possible"""
        M, o = self.M, self.opt
        self.cut = None
        if 'section' in o:
            if o['section']:
                k, v = o['section'].split('=')
                self.cut = ('xyz'.index(k.strip()), float(v))
                if not M.lo[self.cut[0]] < self.cut[1] < M.hi[self.cut[0]]:
                    raise ValueError(f'section {o["section"]} is outside of the part, {k.strip()} goes from {fmt(M.lo[self.cut[0]])} to {fmt(M.hi[self.cut[0]])}')
            return
        if M.round:
            c = [h.p[:2] for h in M.holes if abs(h.d[2]) > .99 and np.linalg.norm(h.p[:2]) > 1]
            ax = 1 if any(abs(q[1]) < .05 for q in c) and not any(abs(q[0]) < .05 for q in c) else 0
            self.cut = (ax, 0.0)
            return
        best = None
        cand = [h for h in M.holes if abs(h.d[2]) > .99]
        for ax in (1, 0):
            vals = {round(h.p[ax], 2) for h in cand} | {round(e[0][ax], 2) for s in self.slots for e in s[1]}
            for f in M.floors:
                p = f[2].representative_point()
                vals.add(round((p.x, p.y)[ax], 2))
            for v in vals:
                got = 0
                for k, hs, sd, _ in self.groups:
                    h = [q for q in hs if abs(q.d[2]) > .99 and abs(q.p[ax] - v) < .05]
                    if h:
                        got += 3 if len(h[0].segs) > 1 else 2 if not h[0].through else .3
                import shapely.geometry as G
                ln = G.LineString([(-1e3, v), (1e3, v)] if ax else [(v, -1e3), (v, 1e3)])
                got += sum(3 for z, _, pg in M.floors if pg.buffer(-.3).intersection(ln).length > .5)
                got *= 1 if ax else .8
                if best is None or got > best[0] + 1e-6:
                    best = (got, ax, v)
        if best and best[0] >= 1.5:
            self.cut = best[1:]

    # ---- views
    def make_views(self):
        M = self.M
        self.V = {'front': View(M, 'front')}
        sides = {g[2] for g in self.groups}
        want = ['right'] + [s for s in ('top', 'bottom', 'left') if s in sides]
        if 'left' in sides and 'right' not in sides:
            want.remove('right')
        if self.need_back:
            want.append('back')
        for n in want:
            self.V[n] = View(M, n)
        self.iso = View(M, 'iso', dirs=((1, -1.15, 1.0) if not M.round else (1, -.8, 1.2), (1, 1 / 1.15, 0) if not M.round else (1, 1.25, 0)))
        self.sec = None
        if self.cut:
            ax, v = self.cut
            h = half(M.shape, ax, v, True)
            N = (0, 1, 0) if ax == 1 else (1, 0, 0)
            self.sec = View(M, 'section', h, (N, (0, 0, -1) if M.round else (1, 0, 0) if ax == 1 else (0, 1, 0)))
            self.sec.solid = h
            fs = cut_faces(M.shape, ax, v)
            self.sec_polys = []
            to = np.array([self.sec.X, self.sec.Y]).T
            for f in fs:
                w = lambda q: np.array([[p.X, p.Y, p.Z] for e in _ordered(q) for p in e]) @ to
                self.sec_polys.append((w(f.outer_wire()), [w(q) for q in f.inner_wires()]))

    def layout(self, size):
        """biggest standard scale at which every view fits. Returns the sheet with the views drawn, or None"""
        W, H = SHEETS[size]
        R = 112 if size == 'A3' else 92                                   # width of the column with the tables
        area = (12, 12, W - 10 - R - 3, H - 14)
        self.area, self.R = area, R
        aw, ah = area[2] - area[0], area[3] - area[1]
        V = self.V
        fw, fh = V['front'].wh
        g = getattr(self, 'air', 0) if self.sch else 0                    # more room between the views for frames and datum letters
        for s in SCALES:
            dr = (28 if self.M.round else 16) + g
            left = 34 + (V['left'].wh[0] * s + 14 if 'left' in V else 0)
            bot = 30 + (V['bottom'].wh[1] * s + 12 if 'bottom' in V else 0)
            w = left + fw * s + 8
            if 'right' in V:
                w += dr + V['right'].wh[0] * s + 10 + g / 2
            h = bot + fh * s + 12 + (V['top'].wh[1] * s + 14 if 'top' in V else 0)
            up = False
            if 'back' in V:                                               # beside the others, or above them
                wb, hb = V['back'].wh * s
                up = w + 36 + wb > aw
                w, h = (max(w, left + wb), h + hb + 28) if up else (w + 36 + wb, h)
            if w > aw or h > ah:
                continue
            S = Sheet(size)
            n = sum(w.startswith('THREAD') for w in self.warn)
            if n:
                S.text(14, H - 14.5, f'DO NOT ORDER YET: {n} open thread question{"s" if n > 1 else ""}, see warnings.txt', 3, c='r', bold=True)
            x, y = area[0] + left, area[1] + bot
            y += min(8 + 1.5 * g, (ah - h) / 2)
            V['front'].place(x, y, s)
            if 'left' in V:
                V['left'].place(x - 26 - V['left'].wh[0] * s, y, s)
            if 'bottom' in V:
                V['bottom'].place(x, y - 24 - V['bottom'].wh[1] * s, s)
            if 'top' in V:
                V['top'].place(x, y + fh * s + 14, s)
            xr = x + fw * s
            if 'right' in V:
                V['right'].place(xr + dr, y, s)
                xr += dr + V['right'].wh[0] * s
            if 'back' in V:
                V['back'].place(x if up else xr + 34, y + (fh * s + (V['top'].wh[1] * s + 14 if 'top' in V else 0) + 28 if up else 0), s)
            self.s = s
            if self._draw(S):
                return S
        return None

    def _draw(self, S):
        M, V = self.M, self.V
        # hidden lines only where they help
        busy = sum(len(q) for q in (V['front'].hid,)) > 70
        self.hidden_off = []
        for n, v in V.items():
            hid = not (n in ('front', 'back') and (busy or self.need_back and n == 'front' and len(v.hid) > 40)) and len(v.hid) < 28
            if n == 'back':
                hid = False
            if not hid and v.hid:
                self.hidden_off.append(n)
            v.draw(S, hid)
        self._centre_lines(S)
        for n, v in V.items():
            a = v.paper()
            S.views.append(a)
            if n == 'bottom':
                S.text((a[0] + a[2]) / 2, a[1] - 7, TITLE[n], 2.2, 'center', c='.25')
            else:
                S.text((a[0] + a[2]) / 2, a[3] + (3.2 if n != 'front' or not self.cut else 6.5 if self.cut[0] else 7.5), TITLE[n], 2.2, 'center', c='.25')
        self._ordinates(S, 'front', M.loops)
        if 'back' in V:
            self._ordinates(S, 'back', self.b_loops)
        self._side_dims(S)
        # section and picture go where there is room
        self.why = ''
        if not self._section(S):
            return False
        self.why = 'symbols'
        if self.sch and not self._symbols(S):
            return False
        if self.sch and self.sec:
            S.txt[self.sec_box] = 1
        self._labels(S)
        self.why = ''
        return self._iso(S)

    def _symbols(self, S):
        """frames, datum letters and boxed sizes. Letters 2.5 high on A4, 3.5 on A3, so that they are 2.5 when A3 is printed on A4"""
        vs = list(self.V.values()) + ([self.sec] if self.sec else [])
        if not hasattr(self, 'places'):
            self.places = gdt.Places(vs, self.M.inside)
        S.txt[S._cells((0, 0, self.area[0] - 1, S.h))] = 1
        S.angles = 40
        return gdt.place(S, self.sch, vs, self.M.inside, self.area, 2.5 if S.size == 'A4' else 3.5, self.places) < 1e9

    def _iso(self, S):
        w, h = self.iso.wh
        A = self.area
        for k in (1.0, .85, .7, .6, .5, .42, .35):
            m = min(105 / w, 75 / h) * k if S.size == 'A3' else min(75 / w, 55 / h) * k
            if w * m < 28 and h * m < 28:
                break
            W = max(w * m + 6, 42)
            q = S.free(W, h * m + 9, A, corner=(1, 1))
            if q:
                self.iso.place(q[0] + (W - w * m) / 2, q[1] + 6, m)
                self.iso.draw(S, False)
                a = self.iso.paper()
                S.text((a[0] + a[2]) / 2, a[1] - 4.5, 'PICTURE, NOT TO SCALE', 2.0, 'center', c='.25')
                return True
        return False

    def _centre_lines(self, S):
        for k, hs, sd, _ in self.groups:
            for h in hs:
                for n, v in self.V.items():
                    if abs(h.d @ v.N) > .999 and (h.d @ v.N < 0 or h.through and n in ('front', 'back') or n == 'front' and n not in self.hidden_off):
                        c, r = v.at(h.p), h.rmax * v.s
                        e = min(r + 1.5, r * 1.6 + .6)
                        for d in ((1, 0), (0, 1)):
                            d = np.array(d) * e
                            S.line([c - d, c + d], .13, '.2', (3, .6, .6, .6) if e > 4 else None, mark=e > 4)
                        if h.thread and (h.d @ v.N < -.99 or h.through):
                            ro = float(h.thread[0][1:]) / 2 * v.s
                            t = np.radians(np.linspace(-80, 190, 40))
                            S.line(c + ro * np.c_[np.cos(t), np.sin(t)], .18)
        if self.M.round:
            for n, v in self.V.items():
                if n in ('front', 'back'):
                    r = self.M.size[0] / 2 * v.s + 3
                    c = v.at((0, 0, 0))
                    for d in ((r, 0), (0, r)):
                        S.line([c - d, c + np.array(d)], .13, '.2', (6, .8, .8, .8))
                elif n in ('right', 'left'):
                    e = np.array((3, 0)) * np.sign(v.X[2])
                    S.line([v.at((0, 0, self.M.lo[2])) - e, v.at((0, 0, self.M.hi[2])) + e], .13, '.2', (6, .8, .8, .8))

    def _ordinates(self, S, n, loops):
        M, v = self.M, self.V[n]
        xs, ys, radii, corners, centres = contour_facts(M, loops, n == 'front', self.slot_arcs)
        a = v.paper()
        X = lambda x: v.at((x, 0, 0))[0]
        Y = lambda y: v.at((0, y, 0))[1]
        self.facts = getattr(self, 'facts', {})
        self.facts[n] = (radii, corners, centres)
        if n == 'front' and not M.round:                                                  # datum and overall size
            for vals in (xs, ys):
                i = 0 if vals is xs else 1
                for k in (M.lo[i], 0.0, M.hi[i]):
                    k = round(k, 3) + 0.0
                    if not any(abs(k - q) < .02 for q in vals):
                        vals[k] = (0, 0)
        small = 2.2
        yb, xl = a[1] - 9, a[0] - 9
        for vals, horiz in ((xs, True), (ys, False)):
            pl = {k: (X(k) if horiz else Y(k)) for k in vals}
            if not pl:
                continue
            lo, hi = (a[0], a[2]) if horiz else (a[1], a[3])
            sp = spread(pl.values(), lo - 3, hi + 3, 3.1)
            for k, p in pl.items():
                q = sp[p]
                f = (vals[k][1] if horiz else vals[k][0])
                e = v.at((k, f, 0) if horiz else (f, k, 0))
                s = pos(k)
                if horiz:
                    S.line([(p, min(e[1] - .8, a[1] + 1e3)), (p, a[1] - 3), (q, yb + 1.5), (q, yb)], .1, '.35')
                    S.occ[S._cells((min(p, q) - .3, yb, max(p, q) + .3, a[1] - .5))] = 1
                    S.text(q, yb - .5, s, small, 'center', 'top', 90)
                else:
                    S.line([(min(e[0] - .8, a[0] + 1e3), p), (a[0] - 3, p), (xl + 1.5, q), (xl, q)], .1, '.35')
                    S.occ[S._cells((xl, min(p, q) - .3, a[0] - .5, max(p, q) + .3))] = 1
                    S.text(xl - .5, q, s, small, 'right', 'center')
        if n == 'front' and not M.round:
            w = max(text_width(pos(k), small) for k in xs) + 1.5
            S.dim(a[0], a[2], yb - w - 5, fmt(M.size[0]), ext=yb - w - 2)
            w = max(text_width(pos(k), small) for k in ys) + 1.5
            S.dim(a[1], a[3], xl - w - 3.2, fmt(M.size[1]), True, ext=xl - w - .5)
            c = np.array([X(0), Y(0)])                                    # datum corner
            wide = getattr(M, 'zero_wide', None)
            for d in ((-7, 0), (0, -7)):
                if not M.zero and not wide:
                    S.line([c, c + d], .35)
            if M.zero:
                S.label('X0 Y0', c, M.zero.rmax * v.s + 2, 2.0, bold=True)
                return
            on = [h for h in M.holes if abs(h.d[2]) > .999 and np.linalg.norm(h.p[:2]) < .02]
            if wide and on:                                               # a circle in a hole would look like one more hole
                S.label('X0 Y0', c, max(h.rmax for h in on) * v.s + 2, 2.0, bold=True)
                return
            S.line(c + 1.6 * np.c_[np.cos(np.linspace(0, 6.3, 30)), np.sin(np.linspace(0, 6.3, 30))], .25)
            if wide:
                S.label('X0 Y0', c, 2.2, 2.0, bold=True)
                return
            S.text(c[0] - 3, c[1] - 6.3, 'X0 Y0', 2.0, 'right', bold=True)

    def _side_dims(self, S):
        """thickness and depth levels under the side view, diameters of round parts"""
        M, V = self.M, self.V
        n = 'right' if 'right' in V else 'left'
        v = V[n]
        a = v.paper()
        P = {round(-z, 2) + 0.0: v.at((0, 0, z))[0] for z in M.levels}
        T = round(M.T, 2)
        P = {k: p for k, p in P.items() if 0 < k < T - .01}
        if P:
            sp = spread(P.values(), a[0] - 8, a[2] + 8, 3.1)
            for k, p in P.items():
                q = sp[p]
                S.line([(p, a[1] - .8), (p, a[1] - 3), (q, a[1] - 7.5), (q, a[1] - 9)], .1, '.35')
                S.text(q, a[1] - 9.5, fmt(k), 2.2, 'center', 'top', 90)
        k = 9.5 + max((text_width(fmt(q), 2.2) for q in P), default=-9)
        S.dim(a[0], a[2], a[1] - k - 6, fmt(T), ext=a[1] - k)
        if M.round:
            rows = sorted(M.shaft.items(), key=lambda q: -q[0])
            said = [b.feat.size for b in self.sch.blocks if b.feat.kind == 'cyl' and not b.feat.members[0]['internal'] and b.text] if self.sch else []
            for d, (t, t0, t1) in rows:
                if any(abs(d - q) < .02 for q in said):
                    continue                                              # the text over the frame says it
                z = (t0 + t1) / 2
                S.label(f'Ø{fmt(d)} {t}'.strip(), v.at((0, d / 2, z)), 0, 2.5, force=True)

    def _section(self, S):
        if not self.sec:
            return True
        ax, c = self.cut
        w, h = self.sec.wh
        A = self.area
        big = [q for q in SCALES if q >= self.s / 5 and w * q < A[2] - A[0] - 6 and h * q < (105 if self.sch and self.M.round else 60) and q <= max(4 * self.s, 2)]
        for m in big:
            W = max(w * m + 8, 46)
            q = S.free(W, h * m + 15, A, corner=(0, 1))
            if q:
                break
        else:
            return False
        v = self.sec
        v.place(q[0] + (W - w * m) / 2, q[1] + 9, m)
        v.draw(S, False)
        import shapely.geometry as G
        ps = []
        for o, inn in self.sec_polys:
            ps.append(G.Polygon(v.uv(o), [v.uv(k) for k in inn]).buffer(0))
        hatch(S, v, ps)
        a = v.paper()
        for k, hs, sd, _ in self.groups:
            for hh in hs:
                if abs(hh.d[2]) > .99 and abs(hh.p[ax] - c) < .05:
                    p, e = v.at(hh.p), v.at(hh.p + hh.d * hh.length)
                    u = (e - p) / np.linalg.norm(e - p)
                    S.line([p - u * 2, e + u * 2], .13, '.2', (3, .6, .6, .6), mark=False)
        self.sec_box = S._cells((a[0] - 3, a[1] - 8, a[2] + 3, a[3] + 5))
        if not self.sch:                                                  # with GD&T the frames come first, their leaders may go in
            S.txt[self.sec_box] = 1
        t = 'SECTION S-S  ' + scale_text(m)
        S.text((a[0] + a[2]) / 2, a[1] - 7, t, 2.5, 'center', bold=True)
        S.text(a[0], a[3] + 2, ('front face on the left' if self.M.round else 'front face up' if ax == 0 else 'back face up'), 2.0, c='.25')
        # cutting line in the main view
        f = self.V['front']
        b = f.paper()
        if ax == 1:
            y = f.at((0, c, 0))[1]
            for x, d in ((b[0] - 1, -1), (b[2] + 1, 1)):
                S.line([(x, y), (x + d * 6, y)], .6)
                S.line([(x + d * 4, y), (x + d * 4, y + 6)], .25); S.arrow((x + d * 4, y), (0, -1), 3)
                S.text(x + d * 4, y + 6.5, 'S', 3, 'center', bold=True)
            S.line([(b[0], y), (b[2], y)], .13, '.2', (6, .8, .8, .8), mark=True)
        else:
            x = f.at((c, 0, 0))[0]
            for y, d in ((b[1] - 1, -1), (b[3] + 1, 1)):
                S.line([(x, y), (x, y + d * 5)], .6)
                S.line([(x, y + d * 4), (x + 6, y + d * 4)], .25); S.arrow((x, y + d * 4), (-1, 0), 3)
                S.text(x + 7, y + d * 4, 'S', 3, 'left', 'center', bold=True)
            S.line([(x, b[1]), (x, b[3])], .13, '.2', (6, .8, .8, .8))
        return True

    def _labels(self, S):
        M, V = self.M, self.V
        for n, v in V.items():                                            # every hole one can see gets its name, through holes from the front
            show = []
            for k, hs, sd, _ in self.groups:
                for h in hs:
                    if abs(h.d @ v.N) > .999 and (sd == n or h.through and (n == 'front' or n in ('right', 'left', 'top', 'bottom') and sd not in V)):
                        show.append((h.id, v.at(h.p), (h.rmax if sd == n else h.r) * v.s))
                    elif sd == 'tilted' and n == 'front':
                        show.append((h.id, v.at(h.p), h.rmax * v.s))
            for k, e, _, sd in self.slots:
                if n == (sd if sd in V else 'front'):
                    show += [(k if len(e) == 1 else f'{k}{i + 1}', v.at((*c, 0)), q[0] / 2 * v.s) for i, (c, q) in enumerate(e)]
            for i, (t, p, r) in enumerate(show):
                S.label(t, p, r + .7, 2.5, bold=True, others=[(q[1], q[2]) for j, q in enumerate(show) if j != i])
        self.points = []
        for n in self.facts:
            radii, corners, centres = self.facts[n]
            v = V[n]
            for p in corners:
                self.points.append((f'P{len(self.points) + 1}', p, 'corner'))
                q = v.at((*p, 0))
                S.fill(q + .5 * np.c_[np.cos(np.linspace(0, 6.3, 12)), np.sin(np.linspace(0, 6.3, 12))])
                S.label(self.points[-1][0], q, .6, 2.2)
            for p, r in centres:
                self.points.append((f'P{len(self.points) + 1}', p, f'centre of R{fmt(r)}'))
                q = v.at((*p, 0))
                for d in ((1.5, 0), (0, 1.5)):
                    S.line([q - d, q + np.array(d)], .13)
                S.label(self.points[-1][0], q, .8, 2.2)
            for (r, own), gs in sorted(radii.items()):
                uniq = []
                for g in gs:
                    m = g[-1][len(g[-1]) // 2]
                    if not any(np.linalg.norm(m - u) < .05 for u in uniq):
                        uniq.append(m)
                best = max(uniq, key=lambda m: m[0] * (-1 if n == 'back' else 1) + .6 * m[1])
                S.label((f'{len(uniq)}x ' if len(uniq) > 1 else '') + f'R{fmt(r)}' + (' round the hole' if own else ''), v.at((*best, 0)), 0, 2.5, force=True)
        for L, a, b in M.loops:
            q = L.rect()
            if not L.outer and a > M.hi[2] - .13 and b < M.lo[2] + .13 and not L.circle and not L.slot():
                c = pg_point(L.pts)
                S.label((M.wide(q) + ' ' if q else '') + 'through', V['front'].at((*c, 0)), 0, 2.5, arrow=False)
        same = {}                                                         # with GD&T: equal pockets get one text, "4X 6.5 x 8.5, 5 deep"
        for (z, sd, pg), q in zip(M.floors, M.floor_size) if self.sch else ():
            if q and not any(np.linalg.norm(np.array(pg.centroid.coords[0]) - c) < .1 for _, e, _, _ in self.slots for c, _ in e):
                same.setdefault((round(z, 2), sd, round(q[0], 2), round(q[1], 2)), []).append(pg)
        for (z, sd, pg), q in zip(M.floors, M.floor_size):
            eq = same.get((round(z, 2), sd, round(q[0], 2), round(q[1], 2)), []) if q else []
            if len(eq) > 1 and pg is not eq[-1]:
                continue
            if M.round and pg.distance(__import__('shapely').geometry.Point(0, 0)) < M.size[0]:
                continue
            if any(np.linalg.norm(np.array(pg.centroid.coords[0]) - c) < .1 for _, e, _, _ in self.slots for c, _ in e):
                continue
            v = V[sd if sd in V else 'front']
            if v.N[2] * (1 if sd == 'front' else -1) < 0:
                continue
            p = pg.representative_point()
            S.label((f'{len(eq)}X ' if len(eq) > 1 else '') + (M.wide(q) + ', ' if q else '') + f'{fmt(M.hi[2] - z if sd == "front" else z - M.lo[2])} deep', v.at((p.x, p.y, 0)), 0, 2.5, arrow=False)
        rnd = lambda k, sd: sum(c[3] for c in M.chamf if c[0] == k and c[1] == sd) > .9 * max((e[0].len for e in M.loops if e[0].outer), default=1e9)
        for k, sd in sorted({(c[0], c[1]) for c in M.chamf}):
            both = bool(self.sch) and 'back' in V and rnd(k, 'front') and rnd(k, 'back')         # with GD&T: one text for both faces
            if both and sd == 'front':
                continue
            q = [c for c in M.chamf if c[0] == k and c[1] == sd and c[2]]
            if sd in V and q:
                hid = lambda c: any(np.linalg.norm(p.mean(0) - V[sd].at((*c[2], 0))) < 4 for p, _ in S.fills)
                L = max(q, key=lambda c: (not hid(c), c[3]))                  # not under a datum triangle or another arrow
                rim = max((e[0].len for e in M.loops if e[0].outer), default=1e9)
                S.label(f'{fmt(k)} x 45°' + (' all round' if sum(c[3] for c in M.chamf if c[0] == k and c[1] == sd) > .9 * rim else '') + (', both faces' if both else ''), V[sd].at((*L[2], 0)), 0, 2.5, force=True)
        if M.round:                                                       # edges and hollow radii in the side view
            v = V['right']
            for c in M.chamf:
                if len(c) > 4 and c[6]:
                    S.label(f'{fmt(c[0])} x 45°', v.at((0, -c[4], c[5])), 0, 2.2, force=True)
            for r, x, z in torus(M.shape):
                S.label(f'R{fmt(r)}', v.at((0, -x, z)), 0, 2.2, force=True)

    # ---- the column on the right
    def frame(self, S, sheet, of, file):
        W, H, R = S.w, S.h, self.R
        x0, x1 = W - 10 - R, W - 10
        S.line([(10, 10), (x1, 10), (x1, H - 10), (10, H - 10), (10, 10)], .7)
        o, d = self.opt, self.A.T.PARTS[self.part]
        fin = o.get('finish') or getattr(self.A.T, 'FINISH', None) or 'As machined, no coating'
        rows = [[('PART', self.part, 1)], [('MATERIAL', o.get('material') or MATERIAL.get(d.get('mat'), d.get('mat', '?')), .62), ('QTY PER GRIPPER', str(self.qty), .38)],
                [('FINISH', fin, 1)], [('SCALE', scale_text(self.s) + ' on ' + S.size, .31), ('UNITS', 'mm', .15), ('TOLERANCE', 'ISO 2768-m', .28), ('REV', o.get('rev', 'A'), .11), ('SHEET', f'{sheet} of {of}', .15)],
                [('FILE', file, .62), ('DATE', time.strftime('%Y-%m-%d'), .38)]]
        y = 10.0
        S.text(x0 + 2, y + 1.6, CREDIT, 2.0); S.text(x1 - 2, y + 1.6, self.A.T.NAME, 2.0, 'right')
        y += 5.6
        S.line([(x0, y), (x1, y)], .25)
        for r in rows[::-1]:
            hh = 10 if r[0][0] == 'PART' else 8.2
            x = x0
            for i, (k, t, f) in enumerate(r):
                w = f * R
                if i:
                    S.line([(x, y), (x, y + hh)], .25)
                S.text(x + 1.5, y + hh - 2.4, k, 1.5, c='.35')
                b = 4 if k == 'PART' else 2.6
                while text_width(t, b) > w - 3 and b > 1.5:
                    b -= .1
                S.text(x + 1.5, y + 1.4, t, b, bold=k == 'PART')
                x += w
            y += hh
            S.line([(x0, y), (x1, y)], .25)
        # third angle sign and status
        S.line([(x0, y + 12), (x1, y + 12)], .25)
        cx, cy = x1 - 26, y + 6
        t = np.linspace(0, 2 * math.pi, 50)
        for r in (4, 2):
            S.line(np.c_[cx + r * np.cos(t), cy + r * np.sin(t)], .3)
        S.line([(cx - 5, cy), (cx + 5, cy)], .13, '.2', (2, .5, .5, .5)); S.line([(cx, cy - 5), (cx, cy + 5)], .13, '.2', (2, .5, .5, .5))
        S.line([(cx + 9, cy - 2), (cx + 19, cy - 4), (cx + 19, cy + 4), (cx + 9, cy + 2), (cx + 9, cy - 2)], .3)
        S.line([(cx + 7, cy), (cx + 21, cy)], .13, '.2', (2, .5, .5, .5))
        S.text(x0 + 2, y + 6.8, STATUS, 2.4 if R > 100 else 2.0, bold=True)
        S.text(x0 + 2, y + 2.2, 'Third angle views' + (f'. {gdt.STANDARD}' if self.sch else ''), 2.2 if R > 100 or not self.sch else 1.8)
        y += 12
        S.line([(x0, 10), (x0, H - 10)], .35)
        return y

    def notes(self):
        M = self.M
        out = ['The STEP file with the same name is the master for the shape. This drawing is the master for threads, tolerances and finish.',
               'General tolerance ISO 2768-m. Only the sizes with their own tolerance are tighter.',
               'Outer edges broken 0.3 at most, no burrs. Ra 3.2.']
        if M.zero:
            out.insert(1, f'X0 Y0 is the middle of hole {M.zero.id}' + (f', datum {M.zero_datum}' if getattr(M, 'zero_datum', None) else '') + '. Numbers without arrows are distances from there.')
        elif getattr(M, 'zero_wide', None):
            w = M.zero_wide
            out.insert(1, ', '.join(f'{a} is ' + (f'the middle plane, datum {w[i]}' if i in w else e) for i, a, e in ((0, 'X0', 'the left edge'), (1, 'Y0', 'the lower edge of the front view'))) + '. Numbers without arrows are distances from there.')
        elif M.round:
            out.insert(1, 'X0 Y0 is the centre line. Depths are measured from the front face.')
        else:
            out.insert(1, 'X0 is the left edge, Y0 the lower edge of the front view, both marked with a circle. Numbers without arrows are distances from there.')
        if any(h.thread for h in M.holes):
            out.append('Threads ISO metric, 6H. The STEP file shows the tap drill size.')
        if any(p[2] == 'corner' for p in self.points):
            out.append('P = corner of the contour before the radius.')
        if self.hidden_off:
            out.append('Hidden lines are left out in some views, the hole table and the section show the depths.')
        if self.sch:
            out[out.index('General tolerance ISO 2768-m. Only the sizes with their own tolerance are tighter.')] = 'ISO 2768-1 m only for sizes without any other tolerance.'
            if any(r.char.startswith('profile') for r in self.sch.rows):
                out[0] += ' Numbers that place or shape a surface with a profile frame are basic too, also without a box.'
            out.insert(0, f'{gdt.STANDARD}. Units mm.')
            out.insert(1, 'A number in a box is basic: it is exact, the frame gives the tolerance.' + (' A number in a circle: see HOW TO CHECK THIS PART.' if self.sch.measure else ''))
            if self.sch.general and self.sch.general[0] is None:
                out.append(self.sch.general[1])
        return out + [n for n in self.opt.get('notes', ())]

    def tables(self):
        """hole kinds as (letter, number, text) and positions as (name, x, y, z)"""
        nm = dict(front='front', back='BACK', top='TOP EDGE', bottom='BOTTOM EDGE', right='RIGHT EDGE', left='LEFT EDGE', tilted='tilted')
        kinds = [(k, len(v), t + ('' if sd == 'front' or v[0].through and len(v[0].segs) == 1 and sd == 'back' else f'. From the {nm[sd]}')) for k, v, sd, t in self.groups]
        for k, e, t, sd in self.slots:
            kinds.append((k, len(e), t))
        pos = []
        zd = self._z_datum()
        for k, v, sd, _ in self.groups:
            for h in v:
                p = [fmt(q) for q in h.p]
                z = fmt(-h.p[2]) if zd is None else fmt(abs(h.p[2] - zd[1]))
                pos.append((h.id, *({'right': ('-', p[1], z), 'left': ('-', p[1], z), 'top': (p[0], '-', z), 'bottom': (p[0], '-', z)}.get(sd, (p[0], p[1], '')))))
        for k, e, t, sd in self.slots:
            for i, (c, _) in enumerate(e):
                pos.append((k if len(e) == 1 else f'{k}{i + 1}', fmt(c[0]), fmt(c[1]), ''))
        for n, p, t in self.points:
            pos.append((n, fmt(p[0]), fmt(p[1]), t if t != 'corner' else ''))
        return kinds, pos

    def column(self, S, y0):
        """notes over the title block, hole table from the top. Returns the positions that found no room"""
        R, x0, h = self.R, S.w - 10 - self.R, 2.2
        ls = []
        for i, n in enumerate(self.notes()):
            for j, q in enumerate(wrap(n, h, R - 9)):
                ls.append((f'{i + 1}.' if j == 0 else '', q))
        y = y0 + 2 + len(ls) * 3.7
        ytop = y + 1.5
        for n, q in ls:
            y -= 3.7
            S.text(x0 + (1 if len(n) > 2 else 2), y, n, h); S.text(x0 + 6.5, y, q, h)
        S.line([(x0, ytop), (x0 + R, ytop)], .25)
        kinds, pos = self.tables()
        y = S.h - 10
        if kinds:
            y -= 5.5
            S.text(x0 + 2, y + 1.2, 'HOLES', 2.5, bold=True); S.text(x0 + R - 2, y + 1.2, 'depths from the face where the hole starts', 1.9, 'right', c='.25')
            S.line([(x0, y), (x0 + R, y)], .35)
            for k, n, t in kinds:
                q = wrap(t, 2.4, R - 25.5)
                hh = 4 * len(q) + 1.4
                for i, l in enumerate(q):
                    S.text(x0 + 22, y - 4 * (i + 1) + .3, l, 2.4)
                S.text(x0 + 2, y - 3.7, k, 2.5, bold=True); S.text(x0 + 10, y - 3.7, f'{n} x', 2.4)
                y -= hh
                S.line([(x0, y), (x0 + R, y)], .13)
            for x in (8, 20):
                S.line([(x0 + x, S.h - 15.5), (x0 + x, y)], .13)
        if y < ytop:
            raise RuntimeError('the hole table does not fit')
        self._positions(S, pos, x0, y - 4, R, ytop)
        return self.rest

    def _positions(self, S, pos, x0, y, R, ybot, h=2.2):
        self.rest = []
        if not pos:
            return
        z = any(p[3] for p in pos)
        zd, exact = self._z_datum(), self._basic_ids()
        cols = 2 if z else 3
        if R > 150:
            cols = int(R / (R / 6 if not z else R / 4))
        w = R / cols
        rh = 4.3 if exact else 3.7
        can = max(0, int((y - 6 - ybot) / rh)) * cols
        if can < len(pos):
            self.rest = pos
            S.text(x0 + 2, y - 3, 'Hole positions: see sheet 2', 2.4, bold=True)
            return
        S.line([(x0, y + 4), (x0 + R, y + 4)], .35)
        S.text(x0 + 2, y + .3, 'POSITIONS from X0 Y0' + ((', Z below the front face' if zd is None else f', Z from datum {zd[0]}') if any(p[2] == '-' or p[1] == '-' for p in pos) else ''), 2.5, bold=True)
        n = math.ceil(len(pos) / cols)
        S.line([(x0, y - 1), (x0 + R, y - 1)], .25)
        for c in range(cols):
            q = pos[c * n:(c + 1) * n]
            if not q:
                break
            x = x0 + c * w
            cx = (.2, .44, .68, .9) if z else (.26, .62, .97)
            for k, t in zip(cx[1:], ('X', 'Y', 'Z' if any(p[2] == '-' or p[1] == '-' for p in pos) else '')):
                S.text(x + k * w - 1, y - 4.2, t, h, 'right', bold=True)
            for i, p in enumerate(q):
                yy = y - 4.2 - (i + 1) * rh
                S.text(x + 2, yy, p[0], h, bold=True)
                for k, t in zip(cx[1:], p[1:]):
                    if t.startswith('centre'):
                        S.text(x + cx[2] * w + 1, yy, t.replace('centre of ', 'ctr '), 1.8)
                    elif t:
                        S.text(x + k * w - 1, yy, t, h, 'right')
                        if p[0] in exact and t != '-':                    # basic
                            tw = text_width(t, h)
                            S.line([(x + k * w - .3, yy - .7), (x + k * w - 1.9 - tw, yy - .7), (x + k * w - 1.9 - tw, yy + h + .7), (x + k * w - .3, yy + h + .7), (x + k * w - .3, yy - .7)], .15)
            if c:
                S.line([(x, y - 1), (x, y - 5 - n * rh)], .13)

    def write(self, path, sizes=('A4', 'A3')):
        from matplotlib.backends.backend_pdf import PdfPages
        self.make_views()
        S = None
        for size in sizes:
            for self.air in (14, 26, 0) if self.sch else (0,):
                self.facts, self.points = {}, []
                S = self.layout(size)
                if S is not None:
                    break
            if S is None:
                continue
            if size == 'A4' and size != sizes[-1] and self.s < min(1, max(SCALES)):
                continue
            keep = S
            try:
                y = self.frame(S, 1, 1, os.path.basename(path))
                rest = self.column(S, y)
            except RuntimeError:
                S = None
                continue
            if rest and size != sizes[-1]:
                S = None
                continue
            break
        if S is None:
            raise RuntimeError('the drawing does not fit on ' + sizes[-1] + (f'. GD&T found no room for {gdt.place.why}. Leave out its view=, or take fewer frames' if self.sch and self.why == 'symbols' else ''))
        pages = [S]
        if rest:                                                          # second sheet with the positions
            S.texts = [t if t[2] != '1 of 1' else (*t[:2], '1 of 2', *t[3:]) for t in S.texts]
            q = Sheet(S.size)
            y = self.frame(q, 2, 2, os.path.basename(path))
            q.text(q.w - 10 - self.R + 2, y + 4, 'Letters: see sheet 1', 2.5)
            self._positions(q, rest, 10, q.h - 16, q.w - 20 - self.R, 12, 2.4)
            pages.append(q)
        if self.sch and (self.sch.measure or self.sch.datums):
            pages += gdt.pages(self, self.sch, 'A4')
            gdt.finish(pages, self.warn)
        else:
            for q in pages:
                for t in q.overlaps():
                    self.warn.append('text on text in the drawing, look at it: ' + t)
        with PdfPages(path, metadata=dict(Title=self.part, Author=CREDIT, Subject=STATUS)) as pdf:
            for p in pages:
                p.page(pdf)
        return pages


def _ordered(wire):
    """points of a wire edge by edge in walking order (3D)"""
    ed = []
    for e in wire.edges():
        n = 2 if str(e.geom_type).endswith('.LINE') else 24
        ed.append([e.position_at(i / (n - 1)) for i in range(n)])
    out = [ed.pop(0)]
    while ed:
        end = out[-1][-1]
        i, f = min(((i, k) for i in range(len(ed)) for k in (0, -1)), key=lambda q: (ed[q[0]][q[1]] - end).length)
        s = ed.pop(i)
        out.append(s[::-1] if f else s)
    return out


# ============================================================================ files
def write_dxf(D, path):
    """true scale, millimetres, x and y as in the front view. Closed contours as polylines with arcs, one layer per depth"""
    import ezdxf
    M = D.M
    doc = ezdxf.new('R2010')
    doc.units = 4
    ms = doc.modelspace()

    def layer(n, c):
        if n not in doc.layers:
            doc.layers.add(n, color=c)
        return dict(layer=n)
    top, bot = M.hi[2], M.lo[2]
    import shapely.geometry as G
    big = max((e[0] for e in M.loops if e[0].outer), key=lambda L: G.Polygon(L.pts).area)
    for L, a, b in M.loops:
        thr = a > top - .13 and b < bot + .13
        hole = L.circle and any(abs(h.d[2]) > .99 and np.linalg.norm(h.p[:2] - L.circle[0]) < .02 and L.circle[1] < h.rmax + .02 for h in M.holes)
        if hole:
            continue
        z = f'Z{fmt(top - a)}_TO_{fmt(top - b)}'
        at = layer('OUTLINE', 7) if L is big else layer('CUTOUT_THROUGH', 1) if thr else layer(('OUTLINE_' if L.outer else 'POCKET_') + z, 5)
        if L.circle:
            ms.add_circle(L.circle[0], L.circle[1], at)
            continue
        pts = []
        for s in L.seq:
            if s[0] == 'L':
                pts.append((*s[1], 0))
            elif s[0] == 'A':
                p = s[-1]
                r, q = p[0] - s[3], p[1] - s[3]
                pts.append((*s[1], math.tan(s[5] / 4) * (1 if r[0] * q[1] - r[1] * q[0] > 0 else -1)))
            else:
                pts += [(*q, 0) for q in s[-1][:-1]]
        ms.add_lwpolyline(pts, format='xyb', close=True, dxfattribs=at)
    for k, hs, sd, _ in D.groups:
        if sd not in ('front', 'back'):
            continue
        h = hs[0]
        n = (f'TAP_{h.thread[0]}' if h.thread else 'HOLE') + ('_THROUGH' if h.through else f'_{fmt(h.depth)}_DEEP_FROM_{sd.upper()}')
        for h in hs:
            ms.add_circle(h.p[:2], h.r, layer(n, 3 if h.thread else 2))
            for r in {round(max(s[3], s[4]), 3) for s in h.segs if max(s[3], s[4]) > h.r + .02}:
                ms.add_circle(h.p[:2], r, layer('COUNTERBORE_FROM_' + sd.upper(), 6))
    doc.saveas(path)


def write_step(D, path):
    from build123d import export_step
    D.M.shape.label = D.part
    export_step(D.M.shape, path)


def price_class(D):
    """which JLCCNC offer fits, from their pages read on 2026-12-25"""
    M = D.M
    a, b, c = sorted(M.size, reverse=True)
    side = any(g[2] not in ('front', 'back') for g in D.groups)
    tight = tight_count(D)
    if M.round and not (D.A.T.PARTS[D.part].get('mat') == '6061' and M.plate):
        return 'standard order, turning'
    if D.A.T.PARTS[D.part].get('mat') != '6061' or '6061' not in D.opt.get('material', '6061'):
        return 'standard order'
    ok = (a <= 100 and b <= 90 and c <= 55 and c >= 5) if side else (a <= 200 and b <= 200 and c <= 15)
    if not ok:
        return 'standard order' + (', holes in the edges' if side else ', outside the size of the monthly offer')
    if len({g[2] for g in D.groups if len(g[1][0].segs) > 1 or not g[1][0].through} | {f[1] for f in M.floors}) > 1:
        return 'standard order, work on both faces'
    s = 'monthly offer size, with side holes' if side else 'monthly offer size, flat'
    if len(M.holes) + len(D.slots) < 8 and not M.floors and not any(h.thread for h in M.holes):
        s += ', may be refused as too simple'
    return s + (f', but {tight} tight size(s): standard order, or finish them at home' if tight else '') + (f', {len(D.sch.rows)} GD&T frame(s): the offer reads only the STEP file, order standard and ask for them' if D.sch and D.sch.rows else '')


def tight_count(D):
    t = [h.tol for h in D.M.holes if h.tol] + [v for h in D.M.holes for v in h.wide_tol.values()] + [v[0] for v in D.M.shaft.values() if v[0]]
    return len(t) + sum(bool(D.M.tol_wide(v)) for v in D.M.widths)


def check_options(T):
    """typing errors in DRAW would be lost without a word"""
    out = [f'DRAW names a part "{n}" that is not in PARTS' for n in getattr(T, 'DRAW', {}) if n not in T.PARTS]
    for n, d in T.PARTS.items():
        o = {**getattr(T, 'DRAW', {}).get(n, {}), **d.get('draw', {})}
        out += [f'{n}: DRAW has an unknown field "{k}". Known: {", ".join(FIELDS)}' for k in o if k not in FIELDS]
        for k, ok, say in (('front', r'[+-]?[xyz]', "'-y'"), ('section', r'\s*[xy]\s*=\s*-?\d+(\.\d+)?\s*', "'y=30'")):
            if o.get(k) and not re.fullmatch(ok, str(o[k])):
                out.append(f'{n}: DRAW {k}={o[k]!r} is not understood, write it like {say}')
        for k, t, say in (('notes', (list, tuple), "['...']"), ('plain', (list, tuple), '[5.0]'), ('threads', dict, "{2.5: 'M3'}"), ('tol', dict, "{12: 'h6'}"), ('gdt', dict, "dict(datums=[...], frames=[...])"), ('views', (list, tuple), "['+y', 'x=0']")):
            if k in o and not isinstance(o[k], t):
                out.append(f'{n}: DRAW {k} must look like {say}')
        if isinstance(o.get('gdt'), dict):
            out += [f'{n}: gdt has an unknown field "{k}". Known: {", ".join(gdt.KEYS["gdt"])}' for k in o['gdt'] if k not in gdt.KEYS['gdt']]
            if o['gdt'].get('mirror') and o['gdt']['mirror'] not in T.PARTS:
                out.append(f'{n}: gdt mirror names a part "{o["gdt"]["mirror"]}" that is not in PARTS')
    return out


def shared():
    """GD&T of the printed parts that more than one table uses. area = the folder that gets the sheet"""
    from gdt_shared_printed import GDT
    return GDT


def options(A, n):
    """all drawing options of a part. gdt=dict(mirror='Other Part') takes the scheme of its mirror image, with x turned round"""
    T = A.T
    one = lambda n: {**DRAW.get(n, {}), **shared().get(n, {}), **getattr(T, 'DRAW', {}).get(n, {}), **T.PARTS[n].get('draw', {})}
    o = one(n)
    g = o.get('gdt')
    if g and g.get('mirror'):
        q = one(g['mirror'])
        if not q.get('gdt'):
            raise gdt.GdtError(f'gdt mirror: "{g["mirror"]}" has no gdt entry')
        o = {**q, **o}
        o['gdt'] = {**gdt.mirrored(q['gdt']), **{k: v for k, v in g.items() if k != 'mirror'}}
        if q.get('views') and 'views' not in one(n):
            o['views'] = [gdt.mirrored_view(v) for v in q['views']]
    return o


def slug(n):
    return re.sub(r'[^a-z0-9.]+', '_', n.lower()).strip('_')


def shape_file(A, n):
    """file with the exact shape of a printed part, as the sheet names it. The hands have STEP files in cad/step, all other tables only their print files.
    No STEP is written beside the sheets: together they would be about 30 MB"""
    area, f = os.path.relpath(A.dir, asm.MECH).replace(os.sep, '/'), n.replace(' ', '_')
    return f'mechanical/{area}/cad/step/{f}.step' if area in ('link', 'rail') else f'mechanical/{area}/print/3mf/{f}.3mf'


def inspect_sheets(A, parts, out, all_of_them):
    """inspection sheets of printed parts -> one PDF each, warnings.txt. Returns the names that failed.
    out = one folder for all. None: drawings/ of the table, and for shared parts drawings/ of their area"""
    warns, bad, done = [], [], []
    for n in parts:
        f = os.path.join(out or os.path.join(asm.MECH, shared().get(n, {}).get('area') or A.dir, 'drawings'), 'inspect_' + slug(n) + '.pdf')
        try:
            os.makedirs(os.path.dirname(f), exist_ok=True)
            if os.path.exists(f):                                         # no old sheet may stay when something goes wrong
                os.remove(f)
            opt = options(A, n)
            if not opt.get('gdt'):
                warns.append(f'{n}: no gdt entry, no inspection sheet')
                print(f'{n}: no gdt entry, no inspection sheet')
                continue
            shape = shape_file(A, n)
            q = gdt.Inspect(A, n, {**opt, 'shape_file': shape}, opt.get('qty', sum(c[1] == n for c in A.T.CH)))
            ps = q.write(f)
            if not os.path.isfile(os.path.join(os.path.dirname(asm.MECH), shape)):
                q.warn.append(f'the sheet names {shape}, that file is missing. Export it')
            done.append(os.path.basename(f))
            print(f'{n}: {os.path.basename(f)}, {len(ps)} sheets, {len(q.sch.rows)} frames, {len(q.sch.measure)} things to measure', flush=True)
            for w in q.warn:
                print('   WARNING', w)
                warns.append(f'{n}: {w}')
        except Exception as e:
            bad.append(n)
            why = f'{os.path.basename(e.filename or "a file")} is open in another program. Close it and run again' if isinstance(e, PermissionError) else f'{type(e).__name__}: {e}'
            print(f'{n}: NOT DRAWN: {why}', flush=True)
            warns.append(f'{n}: NOT DRAWN: {why}')
            if os.environ.get('DEBUG'):
                raise
    out = out or os.path.join(A.dir, 'drawings')
    if all_of_them:
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, 'inspect_warnings.txt'), 'w', encoding='utf8') as fo:
            fo.write('\n'.join(warns) + '\n' if warns else 'no warnings\n')
        old = sorted(q for q in os.listdir(out) if q.startswith('inspect_') and q.endswith('.pdf') and q not in done)
        if old:
            print('sheets of no printed part of this table (fine for bench tools, else delete them):', ', '.join(old))
    print(f'{out}: {len(done)} inspection sheets, {len(warns)} warnings' + (f', NOT DRAWN: {", ".join(bad)}' if bad else ''))
    return bad


def setup():
    """fonts and the local CAD version, once before anything is drawn"""
    global FONT
    gdt.D = sys.modules[__name__]
    import matplotlib
    matplotlib.use('Agg')
    import warnings
    warnings.filterwarnings('ignore', module='build123d')
    matplotlib.rcParams['pdf.fonttype'] = 42
    from matplotlib.font_manager import FontProperties
    from matplotlib import font_manager
    have = {q.name for q in font_manager.fontManager.ttflist}
    FONT = FontProperties(family=[q for q in ('Arial', 'Liberation Sans', 'DejaVu Sans') if q in have][:1], size=10)
    import cadkit_local                                                   # noqa: F401
    import fx_local
    fx_local.QUIET = True


def main(a):
    if not a:
        print(__doc__)
        return 2
    t0 = time.time()
    if not os.path.isfile(os.path.join(a[0] if os.path.isabs(a[0]) else os.path.join(asm.MECH, a[0]), 'table.py')):
        print(f'no table.py in {a[0] if os.path.isabs(a[0]) else os.path.join(asm.MECH, a[0])}')
        return 2
    setup()
    A = asm.Asm(a[0])
    out = next((q[4:] for q in a[1:] if q.startswith('out=')), None)
    names = [q for q in a[1:] if not q.startswith('out=') and q not in ('list', 'inspect', 'features')]
    for n in names:
        if n not in A.T.PARTS:
            print(f'"{n}" is not in the table. Machined parts: ' + ', '.join(k for k, v in A.T.PARTS.items() if v.get('kind') == 'machined'))
            return 2
    wrong = check_options(A.T)
    if wrong:
        print('\n'.join(wrong))
        return 2
    if 'features' in a[1:]:
        for n in names or [n for n, d in A.T.PARTS.items() if d.get('kind') != 'bought']:
            print(f'{n}\n{gdt.Finder(A.shape(n)).listing()}')
        return 0
    printed = [n for n, d in A.T.PARTS.items() if d.get('kind') == 'printed']
    todo = [n for n in names if n in printed and options(A, n).get('gdt')] if names else printed if 'inspect' in a[1:] else []
    bad = inspect_sheets(A, todo, out, not names) if todo else []
    if 'inspect' in a[1:] and not todo:
        print('no printed part with a gdt entry')
        return 2
    names = [n for n in names if n not in todo]
    if 'inspect' in a[1:] or todo and not names:
        print(f'({time.time() - t0:.0f} s)')
        return 1 if bad else 0
    out = out or os.path.join(A.dir, 'drawings')
    parts = names or [n for n, d in A.T.PARTS.items() if d.get('kind') == 'machined']
    if not parts:
        print('no part with kind="machined" in this table')
        return 2
    only_list = 'list' in a[1:]
    if not only_list:
        os.makedirs(out, exist_ok=True)
    rows, warns = [], []
    for n in parts:
        opt = options(A, n)
        qty = opt.get('qty', sum(c[1] == n for c in A.T.CH))
        f = slug(n)
        try:
            if not only_list:
                for e in ('.pdf', '.step', '.dxf'):                       # no old drawing may stay when something goes wrong
                    if os.path.exists(os.path.join(out, f + e)):
                        os.remove(os.path.join(out, f + e))
            D = Drawing(A, n, opt, qty)
            if not qty:
                D.warn.append('not placed in the table (CH), quantity 0')
            if only_list:
                D.points = []
                print(f'{n}: {" x ".join(fmt(v) for v in D.M.size)}')
                for k, m, t in D.tables()[0]:
                    print(f'   {k:2s} {m:2d} x {t}')
            else:
                D.write(os.path.join(out, f + '.pdf'))
                write_step(D, os.path.join(out, f + '.step'))
                if D.flat:
                    write_dxf(D, os.path.join(out, f + '.dxf'))
                th = [h for h in D.M.holes if h.thread]
                print(f'{n}: {f}.pdf, {qty} x, {" x ".join(fmt(v) for v in D.M.size)}, {scale_text(D.s)}')
                rows.append([n, f, f + '.step', f + '.pdf', f + '.dxf' if D.flat else '', opt.get('material') or MATERIAL.get(A.T.PARTS[n].get('mat'), A.T.PARTS[n].get('mat')), opt.get('finish') or getattr(A.T, 'FINISH', None) or 'As machined, no coating',
                             ' x '.join(fmt(v) for v in sorted(D.M.size, reverse=True)), qty, len(th), ' '.join(f'{sum(h.thread[0] == k for h in th)}x{k}' for k in sorted({h.thread[0] for h in th})),
                             tight_count(D), price_class(D), sum(w.startswith('THREAD') for w in D.warn)])
            for w in D.warn:
                print('   WARNING', w)
                warns.append(f'{n}: {w}')
        except Exception as e:
            bad.append(n)
            why = f'{os.path.basename(e.filename or "a file")} is open in another program. Close it and run again' if isinstance(e, PermissionError) else f'{type(e).__name__}: {e}'
            print(f'{n}: NOT DRAWN: {why}')
            warns.append(f'{n}: NOT DRAWN: {why}')
            if os.environ.get('DEBUG'):
                raise
    if not names and not only_list:
        try:
            with open(os.path.join(out, 'machining.csv'), 'w', newline='', encoding='utf-8-sig') as fo:
                w = csv.writer(fo)
                w.writerow(['part', 'name of the files', 'step', 'drawing', 'dxf', 'material', 'finish', 'size mm', 'quantity per gripper', 'threads', 'thread kinds', 'tight sizes', 'price class (JLCCNC, from their web pages)', 'open thread questions'])
                w.writerows([us(c) if isinstance(c, str) else c for c in q] for q in rows)
        except PermissionError:
            bad.append('machining.csv')
            print('machining.csv is open in another program (Excel?). Close it and run again, the old one is still there')
        with open(os.path.join(out, 'warnings.txt'), 'w', encoding='utf8') as fo:
            fo.write('\n'.join(warns) + '\n' if warns else 'no warnings\n')
        old = sorted(q for q in os.listdir(out) if q.rsplit('.', 1)[-1] in ('pdf', 'step', 'dxf') and not q.startswith('inspect_') and q.rsplit('.', 1)[0] not in {slug(n) for n in parts})
        if old:
            print('old files that belong to no machined part any more, please delete:', ', '.join(old))
        print(f'{out}: {len(rows)} drawings, machining.csv, {len(warns)} warnings' + (f', NOT DRAWN: {", ".join(bad)}' if bad else ''))
    print(f'({time.time() - t0:.0f} s)')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
