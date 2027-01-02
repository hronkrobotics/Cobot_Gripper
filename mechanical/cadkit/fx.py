"""Small helper layer over the Fusion API: part scripts work in millimetres and world axes.
The same scripts also run without Fusion, see fx_local.py. Outlines: shapes2d.py."""
import copy
import math
import adsk.core
import adsk.fusion
from shapes2d import *                            # noqa: F401,F403
from shapes2d import _bbox, _unit, axes, bridge_loops   # noqa: F401

app = adsk.core.Application.get()
P3 = adsk.core.Point3D.create
V3 = adsk.core.Vector3D.create
VI = adsk.core.ValueInput.createByReal
OPS = adsk.fusion.FeatureOperations
NEW, JOIN, CUT, COMMON = (OPS.NewBodyFeatureOperation, OPS.JoinFeatureOperation,
                          OPS.CutFeatureOperation, OPS.IntersectFeatureOperation)
WORDS = {'new': NEW, 'join': JOIN, 'cut': CUT, 'common': COMMON}          # the names of fx_local work here as well
DOC_NAME = 'set by asm_fusion'


# ---------------------------------------------------------------- design access
def doc():
    a = app.activeDocument
    if a and a.name.startswith(DOC_NAME):
        return a
    for i in range(app.documents.count):
        d = app.documents.item(i)
        if d.name.startswith(DOC_NAME):
            if app.activeDocument != d:
                d.activate()
            return d
    raise RuntimeError('gripper document is not open')


def design():
    doc()
    return adsk.fusion.Design.cast(app.activeProduct)


def matrix(origin=(0, 0, 0), x=(1, 0, 0), y=(0, 1, 0), z=(0, 0, 1)):
    m = adsk.core.Matrix3D.create()
    m.setWithCoordinateSystem(P3(*[v / 10 for v in origin]), V3(*x), V3(*y), V3(*z))
    return m


def rot_y(deg, origin=(0, 0, 0), flip=False):
    """turn about +Y so that local +Z leans toward +X by deg, then optional half turn about world Z"""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    x, y, z = (c, 0, -s), (0, 1, 0), (s, 0, c)
    if flip:
        f = lambda q: (-q[0], -q[1], q[2])
        x, y, z, origin = f(x), f(y), f(z), f(origin)
    return matrix(origin, x, y, z)


class Part:
    """one component; build(...) calls add features to its single body"""

    def __init__(self, name, transform=None, fresh=True):
        d = design()
        root = d.rootComponent
        if fresh:
            for i in reversed(range(root.occurrences.count)):
                o = root.occurrences.item(i)
                if o.component.name == name:
                    o.deleteMe()
        self.occ = root.occurrences.addNewComponent(transform or adsk.core.Matrix3D.create())
        self.comp = self.occ.component
        self.comp.name = name
        self.name = name
        self.n = 0
        self.tilted = {}
        self.tag, self.tags = '#main', ['#main']

    def bodies(self):
        """the solids of this part (or of this tool) in the component"""
        return [b for b in (self.comp.bRepBodies.item(i) for i in range(self.comp.bRepBodies.count)) if b.name.startswith(self.tag)]

    def _own(self, inp, op):
        """limit a feature to our own solids"""
        if op != NEW and self.bodies():
            inp.participantBodies = self.bodies()

    def _mark(self):
        """new solids get the name tag of whoever is drawing"""
        for i in range(self.comp.bRepBodies.count):
            b = self.comp.bRepBodies.item(i)
            if not any(b.name.startswith(t) for t in self.tags):
                b.name = self.tag

    def plane(self, axis):
        c = self.comp
        if isinstance(axis, tuple):
            if axis not in self.tilted and axis[0] == 'wall':
                for deg in (axis[1] - 90, 90 - axis[1]):                           # the upright base plane 'xz' turned about Z, Fusion decides which way is plus
                    i = c.constructionPlanes.createInput()
                    i.setByAngle(c.zConstructionAxis, adsk.core.ValueInput.createByString('%.6f deg' % deg), c.xZConstructionPlane)
                    pl = c.constructionPlanes.add(i)
                    pl.isLightBulbOn = False
                    n, want = pl.geometry.normal, axes(axis)[2]
                    if abs(n.x * want[0] + n.y * want[1] + n.z * want[2]) > 0.99999:
                        break
                    pl.deleteMe()
                self.tilted[axis] = pl
            if axis not in self.tilted:
                i = c.constructionPlanes.createInput()
                i.setByAngle(c.xConstructionAxis, adsk.core.ValueInput.createByString('%.6f deg' % axis[1]), c.xYConstructionPlane)
                pl = c.constructionPlanes.add(i)
                pl.isLightBulbOn = False
                n, want = pl.geometry.normal, axes(axis)[2]
                if abs(n.x * want[0] + n.y * want[1] + n.z * want[2]) < 0.99999:      # Fusion turned the other way
                    pl.deleteMe()
                    i = c.constructionPlanes.createInput()
                    i.setByAngle(c.xConstructionAxis, adsk.core.ValueInput.createByString('%.6f deg' % -axis[1]), c.xYConstructionPlane)
                    pl = c.constructionPlanes.add(i)
                    pl.isLightBulbOn = False
                self.tilted[axis] = pl
            return self.tilted[axis]
        return {'xz': c.xZConstructionPlane, 'xy': c.xYConstructionPlane, 'yz': c.yZConstructionPlane}[axis]

    def sketch(self, axis, loops, name=None):
        sk = self.comp.sketches.add(self.plane(axis))
        sk.isComputeDeferred = True

        au, av, _ = axes(axis)

        def w(q):
            u, v = q[0] / 10, q[1] / 10
            return sk.modelToSketchSpace(P3(*[u * au[i] + v * av[i] for i in range(3)]))
        for lp in loops:
            self._draw(sk, lp, w)
        sk.isComputeDeferred = False
        sk.isVisible = False
        if name:
            sk.name = name
        return sk

    @staticmethod
    def _draw(sk, lp, w):
        """one closed outline into a sketch, w = outline point -> sketch point"""
        cv = sk.sketchCurves
        if isinstance(lp, tuple) and lp[0] == 'P':
            pts = adsk.core.ObjectCollection.create()
            for q in lp[1]:
                pts.add(w(q))
            cv.sketchFittedSplines.add(pts).isClosed = True
            return
        if isinstance(lp, tuple):
            cv.sketchCircles.addByCenterRadius(w(lp[1]), lp[2] / 10)
            return
        cur, sp, start_pt = lp[0][1], None, None
        for k, g in enumerate(lp[1:]):
            end = g[1][-1] if g[0] == 'S' else g[-1]
            closing = k == len(lp) - 2
            a = sp or w(cur)
            if g[0] == 'L':
                c = cv.sketchLines.addByTwoPoints(a, start_pt if closing and start_pt else w(end))
            elif g[0] == 'A':
                c = cv.sketchArcs.addByThreePoints(a, w(g[1]), start_pt if closing and start_pt else w(end))
            else:
                pts = adsk.core.ObjectCollection.create()
                pts.add(a)                                                        # sketch points as ends keep the outline closed
                for q in list(g[1])[:-1]:
                    pts.add(w(q))
                pts.add(start_pt if closing and start_pt else w(end))
                c = cv.sketchFittedSplines.add(pts)
            s0, s1 = c.startSketchPoint, c.endSketchPoint
            we = w(end)
            sp = s1 if s1.geometry.distanceTo(we) <= s0.geometry.distanceTo(we) else s0
            if start_pt is None:
                start_pt = s0 if sp == s1 else s1
            cur = end

    def _profiles(self, sk, axis, loops, holes):
        """profiles whose outer loop is one of `loops` (not one of `holes`)"""
        out = adsk.core.ObjectCollection.create()
        want, skip = [_bbox(l) for l in loops], [_bbox(l) for l in holes]
        au, av, _ = axes(axis)

        def match(b, lst):
            return any(max(abs(b[i] - q[i]) for i in range(4)) < 0.25 for q in lst)
        for i in range(sk.profiles.count):
            pr = sk.profiles.item(i)
            for j in range(pr.profileLoops.count):
                l = pr.profileLoops.item(j)
                if not l.isOuter:
                    continue
                lo, hi = [1e9, 1e9], [-1e9, -1e9]
                for k in range(l.profileCurves.count):
                    ge = l.profileCurves.item(k).geometry
                    ev = ge.evaluator
                    ok, t0, t1 = ev.getParameterExtents()
                    ok, pts = ev.getPointsAtParameters([t0 + (t1 - t0) * i_ / 24 for i_ in range(25)])
                    for q in pts:
                        g = sk.sketchToModelSpace(q)
                        uv = [g.x * d[0] + g.y * d[1] + g.z * d[2] for d in (au, av)]
                        for t in (0, 1):
                            lo[t], hi[t] = min(lo[t], uv[t] * 10), max(hi[t], uv[t] * 10)
                b = (lo[0], lo[1], hi[0], hi[1])
                if match(b, want) and not match(b, skip):
                    out.add(pr)
        return out

    def ext(self, axis, loops, a, b, op=JOIN, holes=(), name=None):
        """extrude loops (minus holes) from a to b (mm, world position along the plane normal)"""
        op = WORDS.get(op, op)
        loops = list(loops) if isinstance(loops, list) and loops and isinstance(loops[0], list) or (
            isinstance(loops, list) and loops and isinstance(loops[0], tuple) and loops[0][0] in ('C', 'P')) else [loops]
        holes = list(holes)
        self.n += 1
        nm = name or f'{self.name} {self.n}'
        sk = self.sketch(axis, loops + holes, nm + ' sketch')
        pr = self._profiles(sk, axis, loops, holes)
        if len(loops) > 1 and not holes and op != COMMON and (pr.count < len(loops) or sk.profiles.count > len(loops)):
            sk.deleteMe()                                                         # outlines that overlap: Fusion cuts them into pieces, so one after the other
            for i, l in enumerate(loops):
                f = self.ext(axis, l, a, b, JOIN if i and op == NEW else op, (), f'{nm}, {i + 1}')
            return f
        if pr.count < len(loops):
            raise RuntimeError(f'{nm}: {pr.count} profiles for {len(loops)} loops ({sk.profiles.count} in sketch)')
        ex = self.comp.features.extrudeFeatures
        inp = ex.createInput(pr, op if self.bodies() else NEW)
        n = sk.xDirection.crossProduct(sk.yDirection)
        an = axes(axis)[2]
        s = 1 if n.x * an[0] + n.y * an[1] + n.z * an[2] > 0 else -1
        lo, hi = min(a, b) * s / 10, max(a, b) * s / 10
        start, end = (lo, hi) if s > 0 else (hi, lo)
        inp.startExtent = adsk.fusion.OffsetStartDefinition.create(VI(start))
        inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(VI(end - start)),
                             adsk.fusion.ExtentDirections.PositiveExtentDirection)
        self._own(inp, op)
        f = ex.add(inp)
        f.name = nm
        self._mark()
        return f

    def loft(self, sections, op=JOIN, name=None):
        """smooth solid through closed curves at several heights: [(z, smooth([...])), ...], from the lowest to the highest, every curve with the same number of points"""
        op = WORDS.get(op, op)
        self.n += 1
        nm = name or f'{self.name} {self.n}'
        inp = self.comp.features.loftFeatures.createInput(op if self.bodies() else NEW)
        for k, (z, lp) in enumerate(sections, 1):
            sk = self.comp.sketches.add(self._offset('xy', z))
            sk.name = f'{nm}, section {k}'
            self._draw(sk, lp, lambda q: sk.modelToSketchSpace(P3(q[0] / 10, q[1] / 10, z / 10)))
            sk.isVisible = False
            if sk.profiles.count != 1:
                raise RuntimeError(f'{nm}: {sk.profiles.count} profiles in section {k}')
            inp.loftSections.add(sk.profiles.item(0))
        inp.isSolid = True
        self._own(inp, op)
        f = self.comp.features.loftFeatures.add(inp)
        f.name = nm
        self._mark()
        return f

    def text(self, axis, items, at, depth, up, size=4.0, name='Text'):
        """engrave [(string, u, v), ...] centred at (u, v) on the face at position `at`, `depth` deep against `up`"""
        sk = self.comp.sketches.add(self.plane(axis))
        sk.name = name + ' sketch'
        au, av, an = axes(axis)
        w = lambda u, v: sk.modelToSketchSpace(P3(*[(u * au[i] + v * av[i]) / 10 for i in range(3)]))
        col = adsk.core.ObjectCollection.create()
        for t, u, v in items:
            hw = max(4.0, len(t) * size * 0.5)
            i = sk.sketchTexts.createInput2(t, size / 10)
            i.setAsMultiLine(w(u - hw, v - size), w(u + hw, v + size), adsk.core.HorizontalAlignments.CenterHorizontalAlignment,
                             adsk.core.VerticalAlignments.MiddleVerticalAlignment, 0)
            i.fontName = 'Arial'
            i.textStyle = adsk.fusion.TextStyles.TextStyleBold
            col.add(sk.sketchTexts.add(i))
        ex = self.comp.features.extrudeFeatures
        inp = ex.createInput(col, CUT)
        n = sk.xDirection.crossProduct(sk.yDirection)
        s = 1 if n.x * an[0] + n.y * an[1] + n.z * an[2] > 0 else -1
        lo, hi = sorted((at + up * 0.05, at - up * depth))
        lo, hi = (lo * s / 10, hi * s / 10) if s > 0 else (hi * s / 10, lo * s / 10)
        inp.startExtent = adsk.fusion.OffsetStartDefinition.create(VI(lo))
        inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(VI(hi - lo)), adsk.fusion.ExtentDirections.PositiveExtentDirection)
        self._own(inp, CUT)
        f = ex.add(inp)
        f.name = name
        sk.isVisible = False
        self._mark()
        return f

    def turn(self, loop, op=JOIN, at=(0.0, 0.0), axis='z', name=None):
        """turn a half outline [(radius, height), ...] a full turn about an axis parallel to Z (at = x, y) or to Y (axis='y', at = x, z)"""
        op = WORDS.get(op, op)
        c = self.comp
        self.n += 1
        nm = name or f'{self.name} {self.n}'
        pl_name = 'xz' if axis == 'z' else 'xy'
        base = self.plane(pl_name)
        au, av, an = axes(pl_name)
        off = at[1]
        if abs(off) > 1e-9:
            n = base.geometry.normal
            s = 1 if n.x * an[0] + n.y * an[1] + n.z * an[2] > 0 else -1
            i = c.constructionPlanes.createInput()
            i.setByOffset(base, VI(s * off / 10))
            base = c.constructionPlanes.add(i)
            base.isLightBulbOn = False
        sk = c.sketches.add(base)
        sk.name = nm + ' sketch'
        w = lambda q: sk.modelToSketchSpace(P3(*[((q[0] + at[0]) * au[i] + q[1] * av[i] + off * an[i]) / 10 for i in range(3)]))
        return self._revolve(sk, loop, w, op, nm)

    def _revolve(self, sk, loop, w, op, nm):
        sk.isComputeDeferred = True
        self._draw(sk, loop, w)
        hs = [q[1] for q in points(loop)]                                          # noqa: F405
        ax = sk.sketchCurves.sketchLines.addByTwoPoints(w((0, min(hs) - 2)), w((0, max(hs) + 2)))
        ax.isConstruction = True
        sk.isComputeDeferred = False
        sk.isVisible = False
        if sk.profiles.count != 1:
            raise RuntimeError(f'{nm}: {sk.profiles.count} profiles in the turned outline')
        rf = self.comp.features.revolveFeatures
        inp = rf.createInput(sk.profiles.item(0), ax, op if self.bodies() else NEW)
        inp.setAngleExtent(False, VI(2 * math.pi))
        self._own(inp, op)
        f = rf.add(inp)
        f.name = nm
        self._mark()
        return f

    def _offset(self, name, off):
        """plane parallel to a base plane at the world position `off` (mm)"""
        base = self.plane(name)
        if abs(off) < 1e-9:
            return base
        key = (name, round(off, 4))
        if key not in self.tilted:
            n, an = base.geometry.normal, axes(name)[2]
            s = 1 if n.x * an[0] + n.y * an[1] + n.z * an[2] > 0 else -1
            i = self.comp.constructionPlanes.createInput()
            i.setByOffset(base, VI(s * off / 10))
            pl = self.comp.constructionPlanes.add(i)
            pl.isLightBulbOn = False
            self.tilted[key] = pl
        return self.tilted[key]

    def spin(self, loop, at, along, op=JOIN, name=None):
        """turn a half outline [(radius, distance), ...] about the axis through the point `at` in direction `along` ('+x' ... '-z' or a vector)"""
        op = WORDS.get(op, op)
        self.n += 1
        nm = name or f'{self.name} {self.n}'
        d = direction(along)                                                       # noqa: F405
        e = across(d)                                                              # noqa: F405
        n = (d[1] * e[2] - d[2] * e[1], d[2] * e[0] - d[0] * e[2], d[0] * e[1] - d[1] * e[0])
        flat = [k for k in range(3) if abs(abs(n[k]) - 1) < 1e-9]
        if flat:                                                                   # the drawing plane is parallel to a base plane
            pl = self._offset(('yz', 'xz', 'xy')[flat[0]], at[flat[0]])
        else:                                                                      # any other plane: through three points
            s3 = self.comp.sketches.add(self.comp.xYConstructionPlane)
            s3.name = nm + ' axis points'
            pt = [s3.sketchPoints.add(s3.modelToSketchSpace(P3(*[(at[i] + 10 * q[i]) / 10 for i in range(3)]))) for q in ((0, 0, 0), d, e)]
            s3.isVisible = False
            i = self.comp.constructionPlanes.createInput()
            i.setByThreePoints(*pt)
            pl = self.comp.constructionPlanes.add(i)
            pl.isLightBulbOn = False
        sk = self.comp.sketches.add(pl)
        sk.name = nm + ' sketch'
        return self._revolve(sk, loop, lambda q: sk.modelToSketchSpace(P3(*[(at[i] + q[0] * e[i] + q[1] * d[i]) / 10 for i in range(3)])), op, nm)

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
            lo, ho = letters(text, size, u, v)                                     # noqa: F405
            return self.ext(face, lo, off + 0.05, off - depth, CUT, ho, name or text)
        ax, mir, k = {'+y': ('xz', True, 1), '-y': ('xz', False, 1), '+x': ('yz', False, 0), '-x': ('yz', True, 0), '+z': ('xy', False, 2), '-z': ('xy', True, 2)}[face]
        au, av, _ = axes(ax)
        u, v = [sum(a * b for a, b in zip(at, q)) for q in (au, av)]
        up = 1 if face[0] == '+' else -1
        lo, ho = letters(text, size, u, v, mir=mir)                                # noqa: F405
        return self.ext(ax, lo, at[k] + up * 0.05, at[k] - up * depth, CUT, ho, name or text)

    def tool(self, name='Tool'):
        """a second solid inside the same part: build it with the same features, then self.combine(tool, CUT / JOIN / COMMON)"""
        t = copy.copy(self)
        t.name, t.n, t.tag = name, 0, f'#t{len(self.tags)}_'
        self.tags.append(t.tag)
        return t

    def combine(self, tool, op=CUT, name=None):
        mine, its, op = self.bodies(), tool.bodies(), WORDS.get(op, op)
        if not mine or not its or (len(mine) > 1 and op == JOIN):
            raise RuntimeError(f'{self.name}: combine {tool.name}: {len(mine)} target bodies, {len(its)} tool bodies')
        for i, m in enumerate(mine):                 # Fusion takes one target at a time (a row of separate tubes that is trimmed), the tool stays until the last one
            col = adsk.core.ObjectCollection.create()
            for b in its:
                col.add(b)
            inp = self.comp.features.combineFeatures.createInput(m, col)
            inp.operation = op
            inp.isKeepToolBodies = i < len(mine) - 1
            f = self.comp.features.combineFeatures.add(inp)
            f.name = (name or tool.name) + (f' {i + 1}' if len(mine) > 1 else '')
        self._mark()
        return f

    def mirror(self, plane, join=False, name=None):
        """mirror the whole part at a world plane 'yz' (x -> -x), 'xz' or 'xy'; join=True keeps the first half too"""
        old = self.bodies()
        col = adsk.core.ObjectCollection.create()
        for b in old:
            col.add(b)
        have = {b.entityToken for b in old}
        f = self.comp.features.mirrorFeatures.add(self.comp.features.mirrorFeatures.createInput(col, self.plane(plane)))
        f.name = name or 'Mirror'
        new = [f.bodies.item(i) for i in range(f.bodies.count) if f.bodies.item(i).entityToken not in have]
        for b in new:
            b.name = self.tag
        if join:
            c2 = adsk.core.ObjectCollection.create()
            for b in new:
                c2.add(b)
            inp = self.comp.features.combineFeatures.createInput(old[0], c2)
            inp.operation = JOIN
            self.comp.features.combineFeatures.add(inp).name = (name or 'Mirror') + ', joined'
        else:
            for b in old:
                self.comp.features.removeFeatures.add(b).name = (name or 'Mirror') + ', first side removed'
        self._mark()
        return f

    def rcut(self, loop, at=(0.0, 0.0), axis='z', name=None):
        return self.turn(loop, CUT, at, axis, name)

    def cut(self, axis, loops, a, b, holes=(), name=None):
        return self.ext(axis, loops, a, b, CUT, holes, name)

    def bridges(self, axis, centres, r_pocket, r_hole, ceiling, up, hexa=False, step=0.3, name='Bridge steps'):
        """cut the two printable bridge steps above pockets that open on the print bed (up = +1 or -1 along the axis)"""
        st = [bridge_loops(u, v, r_pocket, r_hole, hexa) for u, v in centres]
        self.cut(axis, [q[0] for q in st], ceiling - up * 0.01, ceiling + up * step, name=name + ' 1')
        self.cut(axis, [q[1] for q in st], ceiling, ceiling + up * 2 * step, name=name + ' 2')

    def edges(self, fn):
        out = adsk.core.ObjectCollection.create()
        for body in self.bodies():
            for e in body.edges:
                bb = e.boundingBox
                b = [bb.minPoint.x * 10, bb.minPoint.y * 10, bb.minPoint.z * 10, bb.maxPoint.x * 10, bb.maxPoint.y * 10, bb.maxPoint.z * 10]
                if fn(e, b):
                    out.add(e)
        return out

    def rim(self, axis, at, inner=False):
        """edges of the outer loop (or of the inner loops) of the biggest flat face at position `at` along an axis"""
        k = {'x': 0, 'y': 1, 'z': 2}[axis]
        best = None
        for body in self.bodies():
            for fc in body.faces:
                bb = fc.boundingBox
                lo = (bb.minPoint.x, bb.minPoint.y, bb.minPoint.z)[k] * 10
                hi = (bb.maxPoint.x, bb.maxPoint.y, bb.maxPoint.z)[k] * 10
                if abs(lo - at) < 0.02 and abs(hi - at) < 0.02 and (best is None or fc.area > best.area):
                    best = fc
        out = adsk.core.ObjectCollection.create()
        if best:
            for lp in best.loops:
                if lp.isOuter != inner:
                    for e in lp.edges:
                        out.add(e)
        return out

    def _edge_set(self, sel):
        return sel if isinstance(sel, adsk.core.ObjectCollection) else self.edges(sel)

    def fillet(self, sel, r, name=None, must=True):
        ed = self._edge_set(sel)
        nm = name or f'{self.name} fillet'
        if not ed.count:
            raise RuntimeError(f'{self.name}: no edges for {nm}')
        inp = self.comp.features.filletFeatures.createInput()
        inp.edgeSetInputs.addConstantRadiusEdgeSet(ed, VI(r / 10), True)
        try:
            f = self.comp.features.filletFeatures.add(inp)
        except RuntimeError as err:
            if must:
                raise
            return self._fillet_chains(ed, r, nm, err)
        f.name = nm
        return f

    def _fillet_chains(self, ed, r, nm, err):
        """Fusion refuses a fillet as a whole when one edge is impossible: then every chain of edges for itself, and only the impossible ones are left out"""
        chains = []                                                               # [vertices, tokens]
        for i in range(ed.count):
            e = ed.item(i)
            v = {(e.body.name, q.tempId) for q in (e.startVertex, e.endVertex) if q}
            touch = [c for c in chains if c[0] & v]
            new = [v.union(*[c[0] for c in touch]), [t for c in touch for t in c[1]] + [e.entityToken]]
            chains = [c for c in chains if not any(c is t for t in touch)] + [new]
        if len(chains) < 3 and ed.count > 60:                                      # long chains cost a minute each and fail again
            print(f'   SKIPPED {nm} on {ed.count} edges:', str(err).splitlines()[0][:110])
            return None
        good, left, f = 0, 0, None
        for k, (_, tokens) in enumerate(chains):
            col = adsk.core.ObjectCollection.create()
            for t in tokens:
                for q in design().findEntityByToken(t):
                    if adsk.fusion.BRepEdge.cast(q):
                        col.add(q)
                        break
            if not col.count:
                continue                                                          # already rounded together with a neighbour
            inp = self.comp.features.filletFeatures.createInput()
            inp.edgeSetInputs.addConstantRadiusEdgeSet(col, VI(r / 10), True)
            try:
                g = self.comp.features.filletFeatures.add(inp)
            except RuntimeError:
                left += col.count
                continue
            f = g
            f.name = f'{nm}, {k + 1}'
            good += col.count
        print(f'   {nm}: Fusion wants it in pieces, {len(chains)} chains, {good} edges round, {left} edges SKIPPED')
        return f

    def chamfer(self, sel, c, name=None, must=True):
        ed = self._edge_set(sel)
        nm = name or f'{self.name} chamfer'
        if not ed.count:
            raise RuntimeError(f'{self.name}: no edges for {nm}')
        inp = self.comp.features.chamferFeatures.createInput2()
        inp.chamferEdgeSets.addEqualDistanceChamferEdgeSet(ed, VI(c / 10), True)
        try:
            f = self.comp.features.chamferFeatures.add(inp)
        except RuntimeError as err:
            if must:
                raise
            print(f'   SKIPPED {nm} on {ed.count} edges:', str(err).splitlines()[0][:110])
            return None
        f.name = nm
        return f

    def _empty_cuts(self):
        """deletes cuts that hit nothing, because the part ends before them. Fusion calls them failed, and only knows it after computing"""
        tl = design().timeline
        for i in reversed(range(tl.count)):
            it = tl.item(i)
            if it.isGroup or it.healthState == adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState or 'No target body' not in it.errorOrWarningMessage:
                continue
            f = adsk.fusion.ExtrudeFeature.cast(it.entity)
            if f and f.parentComponent == self.comp and f.operation == CUT:
                nm = f.name
                f.deleteMe()
                sk = self.comp.sketches.itemByName(nm + ' sketch')
                if sk:
                    sk.deleteMe()
                print(f'   {self.name}: "{nm}" had nothing to cut, left out')

    def done(self):
        self._empty_cuts()
        bs = [self.comp.bRepBodies.item(i) for i in range(self.comp.bRepBodies.count)]
        for b in bs:
            b.name = self.name
        tl = design().timeline
        bad = []
        for i in range(tl.count):
            it = tl.item(i)
            if it.isGroup:
                continue
            if it.healthState not in (adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState,
                                      adsk.fusion.FeatureHealthStates.SuppressedFeatureHealthState):
                bad.append((it.name, it.errorOrWarningMessage[:90]))
        v = sum(b.volume for b in bs)
        lo = [min(getattr(b.boundingBox.minPoint, a) for b in bs) * 10 for a in 'xyz']
        hi = [max(getattr(b.boundingBox.maxPoint, a) for b in bs) * 10 for a in 'xyz']
        print(f'{self.name}: bodies {len(bs)}' + (' <-- SHOULD BE 1' if len(bs) != 1 else '') + f', volume {v:.2f} cm3, box', [round(q, 2) for q in lo], [round(q, 2) for q in hi], 'PROBLEMS ' + str(bad) if bad else 'ok')
        return self


def look(eye, target=(0, 0, 90), show=None, hide=(), up=(0, 0, 1), fit=True):
    """aim the camera; show = names to keep visible (None = leave as is)"""
    r = design().rootComponent
    for i in range(r.occurrences.count):
        o = r.occurrences.item(i)
        if show is not None:
            o.isLightBulbOn = any(o.component.name.startswith(n) for n in show) and o.component.name not in hide
        elif o.component.name in hide:
            o.isLightBulbOn = False
    v = app.activeViewport
    c = v.camera
    c.isSmoothTransition = False
    c.target, c.eye, c.upVector = P3(*[q / 10 for q in target]), P3(*[q / 10 for q in eye]), V3(*up)
    c.isFitView = fit
    v.camera = c
    v.refresh()
