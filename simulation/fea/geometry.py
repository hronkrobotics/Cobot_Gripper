"""Gets a solid for the solver: from a STEP file or straight from a CAD kit part script, with changed parameters if wanted.

    solid('C:/x/part.step')                                    a STEP or BREP file
    solid('common/core_parts.py:Motor Plate')                  a part of a kit script, path relative to mechanical/
    solid('rail:Spine Plate')                                  a part of mechanical/rail/table.py (own or bought)
    solid('rail/parts.py:Spine Plate', params={'params.PLATE_T': 6, 'params.BRG.D': 16})
                                                               the same with other numbers. Files on disk are not touched: the
                                                               number is changed while the script is loaded, so everything that is
                                                               calculated from it follows.
    solid(..., patch=[('parts', 'rounded(a, 3)', 'rounded(a, 5)')])
                                                               for numbers that are written inside a function: text that must occur once

Small things that cost many elements and change nothing are left out: engraved text, printed bridge steps and chamfers up to 1 mm.
Set simplify=False to keep them, or simplify=0.5 to drop only chamfers up to 0.5 mm.
The CAD kit has a back end without Fusion (cadkit/fx_local.py) that returns exact OpenCascade solids, so no second one is needed.
"""
import ast
import importlib
import importlib.machinery
import importlib.util
import io
import contextlib
import os
import re
import sys

sys.dont_write_bytecode = True                       # leave no __pycache__ in folders of other people
HERE = os.path.dirname(os.path.abspath(__file__))
MECH = os.path.normpath(os.path.join(HERE, '..', '..', 'mechanical'))
KIT = os.path.join(MECH, 'cadkit')
SEARCH = ('', 'common', 'rail', 'link', 'fusion', 'design')


# ---------------------------------------------------------------- loading scripts with changed numbers
class _Loader(importlib.machinery.SourceFileLoader):
    def __init__(self, name, path, params, patch):
        super().__init__(name, path)
        self.params, self.patch = params, patch

    def get_code(self, fullname):
        s = self.get_data(self.path).decode('utf8')
        for old, new in self.patch:
            n = s.count(old)
            if n != 1:
                raise ValueError(f'patch for {fullname}: text occurs {n} times, must be once: {old!r}')
            s = s.replace(old, new)
        tree = ast.parse(s, self.path)
        for key, val in self.params.items():
            var, *sub = key.split('.')
            for i, st in enumerate(tree.body):
                tg = st.targets if isinstance(st, ast.Assign) else [st.target] if isinstance(st, ast.AnnAssign) else []
                if any(isinstance(q, ast.Name) and q.id == var for t in tg for q in ast.walk(t)):
                    left = var + ''.join(f'[{k!r}]' for k in sub)
                    tree.body.insert(i + 1, ast.parse(f'{left} = {val!r}').body[0])
                    break
            else:
                raise KeyError(f'{fullname} has no top level number called {var}')
        ast.fix_missing_locations(tree)
        return compile(tree, self.path, 'exec')


class _Finder:
    """imports the kit scripts from the given folders, with the changes built in"""

    def __init__(self, dirs, params, patch):
        self.dirs, self.params, self.patch = dirs, params, patch

    def find_spec(self, name, path=None, target=None):
        for d in self.dirs:
            f = os.path.join(d, name + '.py')
            if os.path.exists(f) and name != 'fx':
                return importlib.util.spec_from_file_location(name, f, loader=_Loader(name, f, self.params.get(name, {}), self.patch.get(name, [])))
        return None


def _split(params):
    out = {}
    for k, v in (params or {}).items():
        mod, var = k.split('.', 1)
        out.setdefault(mod, {})[var] = v
    return out


def _find(path):
    for d in SEARCH:
        f = path if os.path.isabs(path) else os.path.join(MECH, d, path)
        if os.path.exists(f):
            return os.path.normpath(f)
    raise FileNotFoundError(f'{path} (looked in mechanical/ and {", ".join(SEARCH[1:])})')


def _snake(s):
    return re.sub(r'\W+', '_', s.strip().lower())


def _makers(mod, part):
    """functions of a script that may build the part, best guess first"""
    fn = {k: f for k, f in vars(mod).items() if callable(f) and getattr(f, '__module__', None) == mod.__name__ and hasattr(f, '__code__') and
          f.__code__.co_argcount - len(f.__defaults__ or ()) == 0}
    src = open(mod.__file__, encoding='utf8').read()
    named = [n.name for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and any(isinstance(q, ast.Constant) and q.value == part for q in ast.walk(n))]
    order = [_snake(part)] + named + [k for k in fn if not k.startswith('_')]
    return [fn[k] for k in dict.fromkeys(order) if k in fn]


@contextlib.contextmanager
def scripts(folder, params=None, patch=None):
    """kit scripts of a folder can be imported inside this block, always fresh from disk"""
    if KIT not in sys.path:
        sys.path.insert(0, KIT)
    import cadkit_local                                              # noqa: F401  "from fx import *" now gives the version without Fusion
    dirs = [folder] + [os.path.join(MECH, d) for d in ('common', 'design', 'fusion') if os.path.join(MECH, d) != folder]
    keep = {os.path.normcase(KIT)}
    pt = {}
    for mod, old, new in patch or ():
        pt.setdefault(mod, []).append((old, new))
    find = _Finder(dirs, _split(params), pt)

    def purge():
        for m, q in list(sys.modules.items()):
            f = getattr(q, '__file__', None)
            if f:
                d = os.path.normcase(os.path.dirname(os.path.abspath(f)))
                if d not in keep and (d.startswith(os.path.normcase(MECH)) or d == os.path.normcase(folder)):
                    del sys.modules[m]
    purge()
    path = list(sys.path)
    sys.meta_path.insert(0, find)
    try:
        yield
    finally:
        sys.meta_path.remove(find)
        sys.path[:] = path
        purge()


def table(gripper, opening=None, params=None):
    """(PARTS, [(group, part, world frame), ...]) of a gripper table at an opening"""
    f = _find(gripper if gripper.endswith('.py') else gripper + '/table.py')
    with scripts(os.path.dirname(f), params):
        t = importlib.import_module(os.path.basename(f)[:-3])
        from frames import mul
        g = t.groups(t.OPENINGS[0] if opening is None else opening)
        return dict(t.PARTS), [(c[0], c[1], mul(g[c[0]], c[2])) for c in t.CH]


def solid(source, params=None, patch=None, simplify=1.0, quiet=True):
    """build123d shape for a source, see the head of this file"""
    if not isinstance(source, str):
        return source
    if source.lower().endswith(('.step', '.stp', '.brep')):
        from build123d import import_step, import_brep
        f = _find(source)
        return import_brep(f) if f.lower().endswith('.brep') else import_step(f)
    k = source.rfind(':')
    if k < 2:
        raise ValueError(f'{source!r}: write "script.py:Part Name", "gripper:Part Name" or a STEP file')
    where, part = source[:k], source[k + 1:].strip()
    f = _find(where if where.endswith('.py') else where + '/table.py')
    with scripts(os.path.dirname(f), params, patch):
        import fx_local
        cls = fx_local.Part
        old = cls.chamfer, cls.bridges, fx_local.TEXT
        lim = float(simplify or 0)
        if lim:
            cls.chamfer = lambda self, sel, c, name=None, must=True: None if c <= lim else old[0](self, sel, c, name, must)
            cls.bridges = lambda self, *a, **q: None
            fx_local.TEXT = False
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out if quiet else sys.stdout):
                mod = importlib.import_module(os.path.basename(f)[:-3])
                fx_local.REG.pop(part, None)
                d = getattr(mod, 'PARTS', {}).get(part)
                if d and 'step' in d:
                    q = next((os.path.join(p, d['step']) for p in ('', os.path.dirname(f), os.path.join(MECH, 'common', 'step'), os.path.join(MECH, 'bought', 'step'),
                                                                 os.path.join(os.path.dirname(f), 'step')) if os.path.exists(os.path.join(p, d['step']))), None)
                    if q is None:
                        raise FileNotFoundError(d['step'])
                    from build123d import import_step
                    return import_step(q)
                if d:
                    m, fn = d['make'].split('.')
                    getattr(importlib.import_module(m), fn)()
                else:
                    for fn in _makers(mod, part):
                        fn()
                        if part in fx_local.REG:
                            break
                if part not in fx_local.REG:
                    raise KeyError(f'{where} makes no part called {part!r}')
                s = fx_local.REG[part]
        finally:
            cls.chamfer, cls.bridges, fx_local.TEXT = old
        for ln in out.getvalue().splitlines():
            if 'NOTE' in ln or 'NOT DONE' in ln or 'NOT VALID' in ln or 'SHOULD BE' in ln:
                print('   CAD kit:', ln.strip())
    if not s.is_valid:
        s = s.fix()
    return s


def place(shape, frame):
    """moves a shape into a frame (origin, x, y, z) of cadkit/frames.py"""
    if frame is None:
        return shape
    from build123d import Location
    from OCP.gp import gp_Trsf
    o, x, y, z = frame
    t = gp_Trsf()
    t.SetValues(x[0], y[0], z[0], o[0], x[1], y[1], z[1], o[1], x[2], y[2], z[2], o[2])
    return shape.moved(Location(t))


def fill_holes(shape, d, keep=()):
    """(shape, number): round holes up to diameter d are plugged. keep = points (x, y, z): holes whose axis passes within 1 mm of one stay open.
    A countersink above the hole stays"""
    from build123d import Plane, Solid
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.GeomAbs import GeomAbs_Cylinder
    plugs = []
    for q in shape.faces():
        a = BRepAdaptor_Surface(q.wrapped)
        if a.GetType() != GeomAbs_Cylinder or a.Cylinder().Radius() > d / 2 + 1e-6 or a.LastUParameter() - a.FirstUParameter() < 6.28:
            continue
        c = a.Cylinder().Axis()
        o, v = [(p.X(), p.Y(), p.Z()) for p in (c.Location(), c.Direction())]
        p = q.position_at(0.25, 0.5)
        n = q.normal_at(p)
        t = sum((x - y) * z for x, y, z in zip(p, o, v))
        if sum(k * (x - y - t * z) for k, x, y, z in zip(n, p, o, v)) > 0:       # a pin, not a hole
            continue
        along = lambda p: sum((x - y) * z for x, y, z in zip(p, o, v))
        if any(sum((x - y - along(p) * z) ** 2 for x, y, z in zip(p, o, v)) < 1 for p in keep):
            continue
        v0, v1 = a.FirstVParameter(), a.LastVParameter()
        plugs.append(Solid.make_cylinder(a.Cylinder().Radius(), v1 - v0, Plane(tuple(x + v0 * z for x, z in zip(o, v)), z_dir=v)))
    if not plugs:
        return shape, 0
    new = shape.fuse(*plugs).clean()
    one = new.solids()
    if len(one) != len(shape.solids()) or not new.is_valid or sum(len(q.shells()) for q in one) != sum(len(q.shells()) for q in shape.solids()):
        print('   NOTE: the holes could not be filled cleanly, the part is used as it is')
        return shape, 0
    return one[0] if len(one) == 1 else new, len(plugs)


# ---------------------------------------------------------------- list of faces, to choose supports and loads
def _axis_name(d):
    for n, i in (('x', 0), ('y', 1), ('z', 2)):
        if abs(abs(d[i]) - 1) < 1e-6:
            return n, i
    return None, None


def faces(shape):
    """[(kind, text, area), ...]: how to write each flat and round face as a selector"""
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Plane
    out, tilted = {}, {}
    for f in shape.faces():
        a = BRepAdaptor_Surface(f.wrapped)
        b = f.bounding_box()
        lo, hi = [b.min.X, b.min.Y, b.min.Z], [b.max.X, b.max.Y, b.max.Z]
        if a.GetType() == GeomAbs_Plane:
            n = f.normal_at()
            ax, i = _axis_name((n.X, n.Y, n.Z))
            z = lambda v, k: round(v, k) + 0.0                       # no "-0"
            if ax:
                t = f'Plane({ax}={z(lo[i], 3):.3f}, side={"+" if (n.X, n.Y, n.Z)[i] > 0 else "-"}1)'
            else:                                                     # all faces in the same tilted plane become one line
                c, v = f.center(), (n.X, n.Y, n.Z)
                dist = sum(p * q for p, q in zip(v, c))
                same = next((k for k, (w, e) in tilted.items() if abs(dist - e) < 5e-3 and max(abs(p - q) for p, q in zip(v, w)) < 1e-4), None)
                t = same or f'Plane(normal=({z(n.X, 4)}, {z(n.Y, 4)}, {z(n.Z, 4)}), at=({z(c.X, 3)}, {z(c.Y, 3)}, {z(c.Z, 3)}))'
                tilted.setdefault(t, (v, dist))
        elif a.GetType() == GeomAbs_Cylinder:
            c = a.Cylinder()
            d, p = c.Axis().Direction(), c.Axis().Location()
            ax, i = _axis_name((d.X(), d.Y(), d.Z()))
            at = [round(v, 3) + 0.0 for k, v in enumerate((p.X(), p.Y(), p.Z())) if k != i]
            t = f"Cyl('{ax}', at=({at[0]}, {at[1]}), r={round(c.Radius(), 4)}, span=({lo[i]:.2f}, {hi[i]:.2f}))" if ax else f'cylinder r {c.Radius():.3f}, axis not along x, y or z'
        else:
            t = 'other ' + str(a.GetType()).split('_')[-1]
        q = out.setdefault(t, [0.0, 0])
        q[0] += f.area
        q[1] += 1
    return sorted(((t, a, n) for t, (a, n) in out.items()), key=lambda q: -q[1])
