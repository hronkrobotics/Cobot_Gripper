"""Stand-in for fx.py (the Fusion back end) that builds the same parts with OpenCascade, so part scripts can be written,
tested and checked without Fusion, by many people at once. Same names, same arguments, same millimetres.

    import cadkit_local            # puts this module in place of "fx"
    import parts_link; parts_link.driver_link()   ->  REG['Driver Link'] is a build123d solid

Operations of a Part: ext, cut, loft, turn, rcut, spin, hole, rod, word, text, bridges, tool, combine, mirror, edges, rim, fillet, chamfer, done.
"""
import math
from build123d import (Compound, Edge, Face, FontStyle, Plane, ShapeList, Solid, Vector, Wire)
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
from OCP.BRepPrimAPI import BRepPrimAPI_MakeRevol
from OCP.gp import gp_Ax1, gp_Dir, gp_Pnt
from shapes2d import *                       # noqa: F401,F403
from shapes2d import _bbox, _unit, axes      # noqa: F401

NEW, JOIN, CUT, COMMON = 'new', 'join', 'cut', 'common'
REG = {}
QUIET = False
TEXT = True


def matrix(origin=(0, 0, 0), x=(1, 0, 0), y=(0, 1, 0), z=(0, 0, 1)):
    return (tuple(origin), tuple(x), tuple(y), tuple(z))


def rot_y(deg, origin=(0, 0, 0), flip=False):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    x, y, z = (c, 0, -s), (0, 1, 0), (s, 0, c)
    if flip:
        f = lambda q: (-q[0], -q[1], q[2])
        x, y, z, origin = f(x), f(y), f(z), f(origin)
    return matrix(origin, x, y, z)


def _solids(s):
    return [] if s is None else list(s.solids())


class Part:
    def __init__(self, name, transform=None, fresh=True):
        self.name, self.shape, self.n = name, None, 0

    # ---- outlines to faces
    def _wire(self, axis, lp, off=0.0):
        au, av, an = axes(axis)
        w = lambda q: Vector(*[q[0] * au[i] + q[1] * av[i] + off * an[i] for i in range(3)])
        if isinstance(lp, tuple) and lp[0] == 'P':
            return Wire([Edge.make_spline([w(q) for q in lp[1]], periodic=True)])
        if isinstance(lp, tuple):
            return Wire([Edge.make_circle(lp[2], Plane(origin=w(lp[1]), x_dir=Vector(*au), z_dir=Vector(*an)))])
        ed, cur, first = [], lp[0][1], lp[0][1]
        segs = lp[1:]
        for k, g in enumerate(segs):
            end = g[1][-1] if g[0] == 'S' else g[-1]
            if k == len(segs) - 1 and math.hypot(end[0] - first[0], end[1] - first[1]) < 1e-5:
                end = first
            if g[0] == 'L':
                if math.hypot(end[0] - cur[0], end[1] - cur[1]) > 1e-7:
                    ed.append(Edge.make_line(w(cur), w(end)))
            elif g[0] == 'A':
                ed.append(Edge.make_three_point_arc(w(cur), w(g[1]), w(end)))
            else:
                ed.append(Edge.make_spline([w(q) for q in [cur] + list(g[1])]))
            cur = end
        if math.hypot(cur[0] - first[0], cur[1] - first[1]) > 1e-6:
            ed.append(Edge.make_line(w(cur), w(first)))
        return Wire(ed)

    def _tool(self, axis, loops, a, b, holes):
        lo, hi = min(a, b), max(a, b)
        d = Vector(*axes(axis)[2]) * (hi - lo)
        mk = lambda lp: Solid.extrude(Face(self._wire(axis, lp, lo)), d)
        out = []
        for lp in loops:
            s = mk(lp)
            bb = _bbox(lp)
            for h in holes:
                q = _bbox(h)
                if q[0] < bb[2] and q[2] > bb[0] and q[1] < bb[3] and q[3] > bb[1]:
                    s = s - mk(h)
            out += _solids(s)
        return out

    def _apply(self, tools, op, nm):
        if self.shape is None or op == NEW:
            self.shape = tools[0] if len(tools) == 1 else tools[0].fuse(*tools[1:])
        elif op == JOIN:
            self.shape = self.shape.fuse(*tools)
        elif op == CUT:
            v = self.shape.volume
            self.shape = self.shape.cut(*tools)
            if abs(self.shape.volume - v) < 1e-6:
                print(f'   NOTE {self.name}: "{nm}" removes nothing (Fusion would stop here)')
        else:
            self.shape = self.shape.intersect(tools[0] if len(tools) == 1 else tools[0].fuse(*tools[1:]))
        if isinstance(self.shape, (list, tuple)):
            self.shape = Compound(children=list(self.shape))
        self.shape = self.shape.clean()
        return nm

    @staticmethod
    def _loops(loops):
        many = isinstance(loops, list) and loops and (isinstance(loops[0], list) or (isinstance(loops[0], tuple) and loops[0][0] in ('C', 'P')))
        return list(loops) if many else [loops]

    # ---- features
    def ext(self, axis, loops, a, b, op=JOIN, holes=(), name=None):
        """extrude loops (minus holes) from a to b (mm, position along the plane normal)"""
        self.n += 1
        nm = name or f'{self.name} {self.n}'
        try:
            return self._apply(self._tool(axis, self._loops(loops), a, b, list(holes)), op, nm)
        except Exception as e:
            raise RuntimeError(f'{self.name}: {nm}: {e}') from e

    def cut(self, axis, loops, a, b, holes=(), name=None):
        return self.ext(axis, loops, a, b, CUT, holes, name)

    def loft(self, sections, op=JOIN, name=None):
        """smooth solid through closed curves at several heights: [(z, smooth([...])), ...], from the lowest to the highest, every curve with the same number of points"""
        self.n += 1
        nm = name or f'{self.name} {self.n}'
        b = BRepOffsetAPI_ThruSections(True, False, 1e-4)
        b.CheckCompatibility(False)
        for z, lp in sections:
            b.AddWire(self._wire('xy', lp, z).wrapped)
        b.Build()
        s = Solid(b.Shape())
        if s.volume < 0:
            s = Solid(s.wrapped.Reversed())
        return self._apply([s], op, nm)

    def turn(self, loop, op=JOIN, at=(0.0, 0.0), axis='z', name=None):
        """turn a half outline [(radius, height), ...] a full turn about an axis parallel to Z (at = x, y) or to Y (axis='y', at = x, z)"""
        self.n += 1
        nm = name or f'{self.name} {self.n}'
        f = Face(self._wire('xz' if axis == 'z' else 'xy', loop))
        d = gp_Dir(0, 0, 1) if axis == 'z' else gp_Dir(0, 1, 0)
        s = Solid(BRepPrimAPI_MakeRevol(f.wrapped, gp_Ax1(gp_Pnt(0, 0, 0), d), 2 * math.pi).Shape())
        if s.volume < 0:
            s = Solid(s.wrapped.Reversed())
        s = s.moved(Plane(origin=(at[0], at[1], 0) if axis == 'z' else (at[0], 0, at[1])).location)
        return self._apply([s], op, nm)

    def rcut(self, loop, at=(0.0, 0.0), axis='z', name=None):
        return self.turn(loop, CUT, at, axis, name)

    def text(self, axis, items, at, depth, up, size=4.0, name='Text'):
        if not TEXT:
            return None
        au, av, an = axes(axis)
        lo, hi = sorted((at + up * 0.05, at - up * depth))
        tools = []
        for t, u, v in items:
            pl = Plane(origin=[u * au[i] + v * av[i] + lo * an[i] for i in range(3)], x_dir=au, z_dir=Vector(*au).cross(Vector(*av)))
            c = Compound.make_text(t, font_size=size * 1.2, font='Arial', font_style=FontStyle.BOLD)
            for f in c.faces():
                tools += _solids(Solid.extrude(pl.from_local_coords(f), Vector(*an) * (hi - lo)))
        return self._apply(tools, CUT, name)

    def bridges(self, axis, centres, r_pocket, r_hole, ceiling, up, hexa=False, step=0.3, name='Bridge steps'):
        """cut the two printable bridge steps above pockets that open on the print bed (up = +1 or -1 along the axis)"""
        st = [bridge_loops(u, v, r_pocket, r_hole, hexa) for u, v in centres]                      # noqa: F405
        self.cut(axis, [q[0] for q in st], ceiling - up * 0.01, ceiling + up * step, name=name + ' 1')
        self.cut(axis, [q[1] for q in st], ceiling, ceiling + up * 2 * step, name=name + ' 2')

    def spin(self, loop, at, along, op=JOIN, name=None):
        """turn a half outline [(radius, distance), ...] about the axis through the point `at` in direction `along` ('+x' ... '-z' or a vector)"""
        self.n += 1
        nm = name or f'{self.name} {self.n}'
        d = direction(along)                                                                       # noqa: F405
        f = Face(self._wire('xz', loop))
        s = Solid(BRepPrimAPI_MakeRevol(f.wrapped, gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1)), 2 * math.pi).Shape())
        if s.volume < 0:
            s = Solid(s.wrapped.Reversed())
        return self._apply([s.moved(Plane(origin=tuple(at), x_dir=across(d), z_dir=d).location)], op, nm)      # noqa: F405

    def hole(self, at, into, d, depth, head=None, sink=0.1, cbore=None, angle=90.0, out=0.5, name=None):
        """round hole, `at` = point (or list of points) on the face, `into` = direction into the material. head = countersink diameter
        (top `sink` below the face), cbore = (diameter, depth). `out` = how far the tool starts above the face"""
        pts = at if isinstance(at, list) else [at]
        for i, q in enumerate(pts):
            self.spin(hole_outline(d, depth, head, sink, cbore, angle, out), q, into, CUT, (name or 'Hole') + (f' {i + 1}' if len(pts) > 1 else ''))      # noqa: F405

    def rod(self, at, along, r, length, r2=None, op=JOIN, name=None):
        """round bar (or cone, r2 = radius at the far end) from the point `at` in direction `along`"""
        return self.spin(rounded([(0, 0), (r, 0), (r if r2 is None else r2, length), (0, length)]), at, along, op, name or 'Rod')      # noqa: F405

    def word(self, text, at, face, size=12.0, depth=0.6, name=None):
        """cut a word (letters O L G A R I N K S) into the flat face that looks to `face` ('+y', '-x', ... or ('wall', deg) = an upright face that looks to the side deg);
        at = centre of the word on that face. Reads right from outside"""
        if isinstance(face, tuple):
            u, v, off = [sum(a * b for a, b in zip(at, q)) for q in axes(face)]
            lo, ho = letters(text, size, u, v)                                                     # noqa: F405
            return self.ext(face, lo, off + 0.05, off - depth, CUT, ho, name or text)
        ax, mir, k = {'+y': ('xz', True, 1), '-y': ('xz', False, 1), '+x': ('yz', False, 0), '-x': ('yz', True, 0), '+z': ('xy', False, 2), '-z': ('xy', True, 2)}[face]
        au, av, _ = axes(ax)
        u, v = [sum(a * b for a, b in zip(at, q)) for q in (au, av)]
        up = 1 if face[0] == '+' else -1
        lo, ho = letters(text, size, u, v, mir=mir)                                                # noqa: F405
        return self.ext(ax, lo, at[k] + up * 0.05, at[k] - up * depth, CUT, ho, name or text)

    def tool(self, name='Tool'):
        """a second solid inside the same part: build it with the same features, then self.combine(tool, CUT / JOIN / COMMON)"""
        return Part(name)

    def combine(self, tool, op=CUT, name=None):
        return self._apply(_solids(tool.shape), op, name or tool.name)

    def mirror(self, plane, join=False, name=None):
        """mirror the whole part at a world plane 'yz' (x -> -x), 'xz' or 'xy'; join=True keeps the first half too"""
        m = self.shape.mirror({'yz': Plane.YZ, 'xz': Plane.XZ, 'xy': Plane.XY}[plane])
        if join:
            return self._apply(_solids(m), JOIN, name or 'Mirror')
        so = _solids(m)
        self.shape = so[0] if len(so) == 1 else Compound(children=so)
        return name or 'Mirror'

    # ---- edges
    def edges(self, fn):
        """edges for which fn(edge, [x0, y0, z0, x1, y1, z1]) is true; use only the box, so the same line works in Fusion"""
        out = ShapeList()
        for e in self.shape.edges():
            q = e.bounding_box()
            if fn(e, [q.min.X, q.min.Y, q.min.Z, q.max.X, q.max.Y, q.max.Z]):
                out.append(e)
        return out

    def rim(self, axis, at, inner=False):
        """edges of the outer loop (or of the inner loops) of the biggest flat face at position `at` along an axis"""
        k = {'x': 'X', 'y': 'Y', 'z': 'Z'}[axis]
        best = None
        for f in self.shape.faces():
            q = f.bounding_box()
            if abs(getattr(q.min, k) - at) < 0.02 and abs(getattr(q.max, k) - at) < 0.02 and (best is None or f.area > best.area):
                best = f
        out = ShapeList()
        if best is not None:
            for w in (best.inner_wires() if inner else [best.outer_wire()]):
                out += w.edges()
        return out

    def _round(self, sel, r, nm, must, kind):
        ed = sel if isinstance(sel, (list, tuple)) else self.edges(sel)
        if not ed:
            raise RuntimeError(f'{self.name}: no edges for {nm}')
        try:
            v = self.shape.volume
            s = self.shape.fillet(r, ed) if kind == 'fillet' else self.shape.chamfer(r, None, ed)
            if not s.is_valid or s.volume <= 0 or abs(s.volume - v) > 0.5 * v:
                raise RuntimeError('result not valid')
            self.shape = s
        except Exception as err:                                      # OpenCascade gives up on some edges that Fusion can do
            print(f"   {'NOT DONE LOCALLY' if must else 'SKIPPED'} {self.name}: {nm} on {len(ed)} edges:", str(err).splitlines()[0][:110] if str(err) else type(err).__name__)
            return None
        return nm

    def fillet(self, sel, r, name=None, must=True):
        return self._round(sel, r, name or f'{self.name} fillet', must, 'fillet')

    def chamfer(self, sel, c, name=None, must=True):
        return self._round(sel, c, name or f'{self.name} chamfer', must, 'chamfer')

    def done(self):
        so = _solids(self.shape)
        q = self.shape.bounding_box()
        lo, hi = [q.min.X, q.min.Y, q.min.Z], [q.max.X, q.max.Y, q.max.Z]
        self.volume = sum(s.volume for s in so) / 1000
        if len(so) == 1:
            self.shape = so[0]
        self.shape.label = self.name
        REG[self.name] = self.shape
        if not QUIET or len(so) != 1:
            print(f'{self.name}: bodies {len(so)}' + (' <-- SHOULD BE 1' if len(so) != 1 else '') + f', volume {self.volume:.2f} cm3, box', [round(v, 2) for v in lo], [round(v, 2) for v in hi], 'ok' if self.shape.is_valid else 'SHAPE NOT VALID')
        return self
