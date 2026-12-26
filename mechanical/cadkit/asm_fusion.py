"""Builds a gripper in Fusion from its table.py: native parts, groups, joints, motion links, materials, colours.

Extra entries in table.py for Fusion:
    DOC      name of the Fusion document
    JOINTS   [('slide'|'turn', name, moving group, fixed group, (x, y, z) at the first opening, 'x'|'y'|'z', (low, high) or None), ...]
    LINKS    [(name, joint 1, joint 2, 'value 1', 'value 2', reversed), ...]
    DRIVE    (joint name, function opening -> joint value in mm or degrees)
Use from Fusion:
    import sys; sys.path.insert(0, r'...\\mechanical\\cadkit')
    import asm_fusion as f; f.open_table('rail'); f.parts('Spine Plate', ...); f.build(); f.joints(); f.pose(70)
"""
import importlib
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
MECH = os.path.dirname(HERE)
T = None
fx = None
GRIP = None
SP, ST = None, set()

# name: density kg/m3, E MPa, nu, yield MPa, tensile MPa (printed: maker data or typical, see mechanical/README.md)
PLASTIC = {'petcf': ('PET-CF, North Print 3D', 1310, 3500, 0.35, 40, 50), 'asagf': ('ASA-GF, North Print 3D', 1150, 2900, 0.36, 35, 42),
           'tpu': ('TPU 95A', 1210, 45, 0.45, 8, 35), 'peba': ('PEBA 90A', 1010, 75, 0.45, 8, 40), 'pom': ('POM', 1410, 2900, 0.35, 65, 70), 'pcb': ('FR4 board', 1900, 18000, 0.2, 200, 250)}
STOCK = {'6061': 'Aluminum 6061', 'steel': 'Steel', 'stainless': 'Stainless Steel 304', 'brass': 'Brass', 'copper': 'Copper'}


def open_table(name):
    """(re)loads every script of a gripper, newest version"""
    global T, fx, GRIP
    GRIP = os.path.join(MECH, name)
    for d in (HERE, os.path.join(MECH, 'common'), GRIP):
        if d in sys.path:
            sys.path.remove(d)
        sys.path.insert(0, d)
    old = sys.modules.get('table')                 # the folder of the gripper that was open before counts as well
    dirs = [HERE, os.path.join(MECH, 'common'), GRIP] + [q.path for q in os.scandir(MECH) if q.is_dir()] + ([os.path.dirname(old.__file__)] if old else [])
    here = {os.path.normcase(os.path.abspath(d)) for d in dirs}
    for m, mod in list(sys.modules.items()):
        f = getattr(mod, '__file__', None)
        if f and mod is not sys.modules.get(__name__) and os.path.normcase(os.path.dirname(os.path.abspath(f))) in here:
            del sys.modules[m]
    fx = importlib.import_module('fx')
    T = importlib.import_module('table')
    T.DOC = getattr(T, 'DOC', T.NAME)
    fx.DOC_NAME = T.DOC
    global SP, ST
    SP = importlib.import_module('springs')
    ST = SP.stretched(T)                           # groups with a spring: one spring for every opening in SP.SHOW, only the right one is visible
    for part in {c[1] for c in T.CH if c[0] in ST}:
        for o in SP.SHOW:
            d = T.PARTS[SP.name(part, o)] = dict(T.PARTS[part], step=f'{part}_at_{o}.step')
            if d.get('g'):                         # Fusion weighs hidden parts too: every one carries its share, so the hand has the right mass
                d['g'] /= len(SP.SHOW)
    return T


def _lib(kind):
    for n in ('Fusion ' + kind + ' Library', 'Fusion 360 ' + kind + ' Library'):
        q = fx.app.materialLibraries.itemByName(n)
        if q:
            return q
    raise RuntimeError(kind)


def material(key):
    d = fx.design()
    name = PLASTIC[key][0] if key in PLASTIC else STOCK[key]
    m = d.materials.itemByName(name)
    if m:
        return m
    src = _lib('Material').materials
    if key in PLASTIC:
        _, rho, e, nu, sy, su = PLASTIC[key]
        m = d.materials.addByCopy(src.itemByName('ABS Plastic'), name)
        for k, v in (('structural_Density', rho), ('structural_Young_modulus', e * 1000.0), ('structural_Poisson_ratio', nu),
                     ('structural_Shear_modulus', e * 1000.0 / 2 / (1 + nu)), ('structural_Minimum_yield_stress', sy * 1000.0), ('structural_Minimum_tensile_strength', su * 1000.0)):
            m.materialProperties.itemById(k).value = float(v)
        return m
    s = src.itemByName(name)
    if not s:
        s = next((src.item(i) for i in range(src.count) if src.item(i).name.startswith(name.split(' ')[0])), None)
    if not s:
        raise RuntimeError('no material ' + name)
    return d.materials.addByCopy(s, name)


def colour(rgb):
    import adsk.core
    rgb = tuple(int(round(255 * q)) if max(rgb) <= 1 else int(q) for q in rgb)
    if max(rgb) < 75:                              # Fusion shows a dark plastic as a black hole: lighter, so that edges can be seen
        rgb = tuple(q + 30 for q in rgb)
    d = fx.design()
    name = 'c_%02x%02x%02x' % rgb
    a = d.appearances.itemByName(name)
    if not a:
        a = d.appearances.addByCopy(_lib('Appearance').appearances.itemByName('Plastic - Matte (Black)'), name)
        for i in range(a.appearanceProperties.count):
            q = a.appearanceProperties.item(i)
            if q.objectType.endswith('ColorProperty'):
                q.value = adsk.core.Color.create(*rgb, 255)
    return a


def comp_named(name):
    d = fx.design()
    for i in range(d.allComponents.count):
        if d.allComponents.item(i).name == name:
            return d.allComponents.item(i)
    return None


def _weighed(comp, part, base):
    """the same material with another density, so that the part weighs what the table says (bought parts: data sheet, printed parts: with infill)"""
    g = T.PARTS[part].get('g')
    if not g:
        if SP and ' at ' in part:                  # a spring without a weight in the table: its copies share the weight
            name = f'{base.name}, one of {len(SP.SHOW)} drawings of a spring'
            m = fx.design().materials.itemByName(name)
            if not m:
                m = fx.design().materials.addByCopy(base, name)
                q = m.materialProperties.itemById('structural_Density')
                q.value = q.value / len(SP.SHOW)
            return m
        return base
    vol = sum(b.volume for q in [comp] + [comp.allOccurrences.item(i) for i in range(comp.allOccurrences.count)] for b in q.bRepBodies)      # cm3
    name = f'{base.name}, {part} {g:g} g'
    m = fx.design().materials.itemByName(name)
    if not m:
        m = fx.design().materials.addByCopy(base, name)
        m.materialProperties.itemById('structural_Density').value = g / vol * 1000.0
    return m


def paint(comp, part):
    import asm
    d = T.PARTS[part]
    own = [b.appearance.name for c in [comp] + [comp.allOccurrences.item(i).component for i in range(comp.allOccurrences.count)] for b in c.bRepBodies]
    keep = 'step' in d and len(set(own)) > 1       # the file has colours of its own (cable, motor, board, bearing): they say more than one colour
    ma = _weighed(comp, part, material(d.get('mat', 'steel')))
    ap = colour(d.get('col') or asm.COL.get(d.get('mat'), (.6, .6, .65)))
    for c in [comp] + [comp.allOccurrences.item(i).component for i in range(comp.allOccurrences.count)]:
        for b in c.bRepBodies:
            b.material = ma
            if not keep:
                b.appearance = ap


def parts(*names):
    """builds the named own parts (all when none is named) at the top level"""
    for n in names or [k for k, v in T.PARTS.items() if 'make' in v and any(c[1] == k for c in T.CH)]:
        t = time.time()
        m, f = T.PARTS[n]['make'].split('.')
        getattr(importlib.import_module(m), f)()
        paint(comp_named(n), n)
        fx.adsk.doEvents()
        print(f'   {n} {time.time() - t:.1f} s')


# The makers' own CAD files, for the owner's private Fusion file (never publish them). Same origin and axes as our own model of that part.
# Set USE_MAKER = False before building a file that goes into the public repo: then our own redrawn model with the same dimensions is used.
USE_MAKER = True
MAKER = {'ak45_10': os.path.join(os.path.dirname(MECH), '_media_in', 'cad', 'cubemars_ak45_10', 'ak45_10_solid.step')}


def _file(part):
    d = T.PARTS[part]
    if USE_MAKER and os.path.exists(MAKER.get(part, '')):
        return MAKER[part], None
    if d.get('sup') and os.path.exists(d['sup'][0]):
        return d['sup'][0], d['sup'][1]
    for q in ('', GRIP, os.path.join(GRIP, 'step'), os.path.join(MECH, 'common', 'step'), os.path.join(MECH, 'bought', 'step')):
        f = os.path.join(q, d['step'])
        if os.path.exists(f):
            return f, None
    raise FileNotFoundError(d['step'])


def _name(comp, name):
    """gives a component exactly this name. Makers' files bring components of their own with names like 'body': those get a longer name first,
    otherwise Fusion would call ours 'body (1)' without a word"""
    d = fx.design()
    for i in range(d.allComponents.count):
        c = d.allComponents.item(i)
        if c.name == name and c.id != comp.id:
            c.name = name + ' inside'
    comp.name = name
    if comp.name != name:
        raise RuntimeError(f'Fusion calls {name} {comp.name}')


def _settle(comp):
    """fixes the solids inside an imported file where the file has them. Fusion works their places out late: a copy that is made before
    that shows them all at the origin of the part (found with the brake resistor, 2026-12-25)"""
    while True:                                                # the list reorders itself while we change it
        todo = [q for q in (comp.occurrences.item(i) for i in range(comp.occurrences.count)) if q.transform2.asArray() and not q.isGroundToParent]
        if not todo:
            break
        for q in todo:
            q.isGroundToParent = True
    for i in range(comp.occurrences.count):
        _settle(comp.occurrences.item(i).component)


def _shift(occ):
    """largest distance of any solid inside a placed part from its place in the file, mm"""
    back, e = occ.transform2.copy(), 0.0
    back.invert()
    for c in occ.childOccurrences:
        m = c.transform2.copy()
        m.transformBy(back)
        a, b = m.asArray(), c.nativeObject.transform2.asArray()
        e = max(e, _shift(c), max(abs(a[i] - b[i]) for i in (3, 7, 11)) * 10, max(abs(a[i] - b[i]) for i in (0, 1, 2, 4, 5, 6, 8, 9, 10)) * 100)
    return e


def bring(part):
    import adsk.fusion
    c = comp_named(part)
    if c:
        return c
    f, _ = _file(part)
    im = fx.app.importManager
    res = im.importToTarget2(im.createSTEPImportOptions(f), fx.design().rootComponent)
    occ = adsk.fusion.Occurrence.cast(res.item(0))
    _name(occ.component, part)
    _settle(occ.component)
    paint(occ.component, part)
    return occ.component


def _off(m, f):
    """largest difference between a Fusion matrix and one of our frames, mm (axes: 0.01)"""
    a, b = m.asArray(), fx.matrix(*f).asArray()
    return max(max(abs(a[i] - b[i]) for i in (3, 7, 11)) * 10, max(abs(a[i] - b[i]) for i in (0, 1, 2, 4, 5, 6, 8, 9, 10)) * 100)


def _local(part, f):
    from frames import inverse, mul
    d = T.PARTS[part]
    if 'step' in d and d.get('sup') and os.path.exists(d['sup'][0]):
        return mul(f, inverse(d['sup'][1]))
    return f


def bought():
    n = 0
    for p in dict.fromkeys(q for g, p, _, _ in T.CH for q in ([SP.name(p, o) for o in SP.SHOW] if g in ST else [p])):
        if 'step' in T.PARTS[p] and not comp_named(p):
            t = time.time()
            bring(p)
            n += 1
            print(f'   {p} {time.time() - t:.1f} s')
    print('imported', n)


def build():
    """groups at the origin, parts at their place for the first opening (every placement is read back)"""
    from frames import I, mul
    root = fx.design().rootComponent
    gf, gocc = T.groups(T.OPENINGS[0]), {}
    for i in reversed(range(root.occurrences.count)):
        if root.occurrences.item(i).component.name in gf:
            raise RuntimeError('assembly is already there, call unbuild() first')
    for g in gf:
        o = root.occurrences.addNewComponent(fx.matrix(*I))
        _name(o.component, g)
        gocc[g] = o
    for grp, part, f, _ in T.CH:
        if grp in ST:
            for o in SP.SHOW:
                w = SP.square(mul(T.groups(o)[grp], f))
                q = gocc[grp].component.occurrences.addExistingComponent(bring(SP.name(part, o)), fx.matrix(*w))
                if _off(q.transform2, w) > 1e-3:
                    raise RuntimeError('cannot place ' + part)
                q.isLightBulbOn = o == SP.SHOW[0]
            continue
        c = bring(part) if 'step' in T.PARTS[part] else comp_named(part)
        if c is None:
            raise RuntimeError('not built yet: ' + part)
        w = mul(gf[grp], _local(part, f))
        o = gocc[grp].component.occurrences.addExistingComponent(c, fx.matrix(*w))
        if _off(o.transform2, w) > 1e-3:
            raise RuntimeError('cannot place ' + part)
    keep = {o.component.id for o in gocc.values()}
    for i in reversed(range(root.occurrences.count)):
        o = root.occurrences.item(i)
        if o.component.id not in keep:
            root.features.removeFeatures.add(o)
    if root.occurrences.count != len(gf):
        raise RuntimeError(f'{root.occurrences.count} groups instead of {len(gf)}')
    print('placed', len(T.CH), 'parts in', len(gf), 'groups')


def unbuild():
    """drop the assembly, keep the part definitions"""
    import adsk.fusion
    d = fx.design()
    tl = d.timeline
    first = next(iter(T.groups(T.OPENINGS[0])))
    for i in range(tl.count):
        it = tl.item(i)
        if it.isGroup:
            continue
        o = adsk.fusion.Occurrence.cast(it.entity)
        if o and o.component.name == first:
            it.rollTo(True)
            tl.deleteAllAfterMarker()
            break
    print('timeline', tl.count, 'top-level parts', d.rootComponent.occurrences.count)


def swap(*names, show=70, old=None, check=True):
    """puts the newest version of own parts into the finished assembly: builds the part, places it in its groups, takes the old one out.
    Joints and camera stay. Rolling the timeline closes the hand, so it is opened to `show` again at the end. For small changes while somebody looks at the model; a big change is better built fresh.
    old: {new name: old name} when a part gets another name, also when one part becomes two.
    check=False: when more parts follow, the last call checks"""
    import adsk.fusion
    from frames import mul
    root, tl = fx.design().rootComponent, fx.design().timeline
    gf, was, first = T.groups(T.OPENINGS[0]), {}, None
    for n in names:
        was[n] = comp_named((old or {}).get(n, n))
        if was[n] is None:
            raise RuntimeError('not in the assembly: ' + n)
    for c in was.values():
        if not c.name.endswith(' before'):
            c.name += ' before'
    for i in range(tl.count):                      # the new parts are drawn before the assembly begins in the timeline: many times faster than at its end
        o = None if tl.item(i).isGroup else adsk.fusion.Occurrence.cast(tl.item(i).entity)
        if o and o.component.name == next(iter(gf)):
            first = tl.item(i)
            break
    first.rollTo(True)
    parts(*names)
    t = time.time()
    tl.moveToEnd()
    print(f'   assembly back {time.time() - t:.1f} s')
    for n in names:
        gone, new, g, put, out = was[n], comp_named(n), _group_occ(), 0, 0
        for grp, part, f, _ in T.CH:
            if part == n:
                w = mul(gf[grp], _local(part, f))
                o = g[grp].component.occurrences.addExistingComponent(new, fx.matrix(*w))
                if _off(o.transform2, w) > 1e-3:
                    raise RuntimeError('cannot place ' + part)
                o.isGroundToParent = True
                put += 1
        for grp in {c[0] for c in T.CH if c[1] == n}:
            q = g[grp].component.occurrences
            for i in reversed(range(q.count)):
                if q.item(i).component == gone:
                    q.item(i).deleteMe()
                    out += 1
        for i in reversed(range(root.occurrences.count)):
            if root.occurrences.item(i).component == new:
                root.features.removeFeatures.add(root.occurrences.item(i))
        if put != out or put == 0:
            raise RuntimeError(f'{n}: {put} new ones for {out} old ones')
        print('   swapped', n, put)
    place(show)
    if check and errors(show, True) > 0.1:
        raise RuntimeError('parts are not where the table says')


def resettle():
    """moves every part that stands elsewhere than the table says (after a change of the table, mostly bought parts) to its new place"""
    from frames import mul
    gf, n = T.groups(T.OPENINGS[0]), 0
    for gname, o in _group_occ().items():
        if gname not in gf or gname in ST:
            continue
        q = o.component.occurrences
        have = [q.item(i) for i in range(q.count)]
        want = [(p, mul(gf[gname], _local(p, f))) for g, p, f, _ in T.CH if g == gname]
        for c in list(have):                                                  # those that are right first
            i = next((i for i, (p, w) in enumerate(want) if p == c.component.name and _off(c.transform2, w) < 1e-3), None)
            if i is not None:
                want.pop(i)
                have.remove(c)
        for c in have:                                                        # the rest: a new one at the new place, the old one out
            i = next((i for i, (p, w) in enumerate(want) if p == c.component.name), None)
            if i is None:
                raise RuntimeError(f'{c.component.name} is not in the table for {gname}')
            comp, w = c.component, want.pop(i)[1]
            new = q.addExistingComponent(comp, fx.matrix(*w))
            if _off(new.transform2, w) > 1e-3:
                raise RuntimeError('cannot place ' + comp.name)
            new.isGroundToParent = True
            c.deleteMe()
            n += 1
        if want:
            raise RuntimeError('missing parts %s' % [p for p, _ in want])
    print('   moved to a new place:', n)


def lock_parts():
    d = fx.design()
    n = 0
    for i in range(d.allComponents.count):
        c = d.allComponents.item(i)
        if c == d.rootComponent:
            continue
        while True:                                            # the list reorders itself while we change it
            todo = [c.occurrences.item(k) for k in range(c.occurrences.count) if not c.occurrences.item(k).isGroundToParent]
            if not todo:
                break
            for o in todo:
                o.isGroundToParent = True
                n += 1
    print('parts locked', n)


def _group_occ():
    root = fx.design().rootComponent
    return {root.occurrences.item(i).component.name: root.occurrences.item(i) for i in range(root.occurrences.count)}


def joints():
    import adsk.core
    import adsk.fusion
    root = fx.design().rootComponent
    g = _group_occ()
    first = next(iter(T.groups(T.OPENINGS[0])))
    g[first].isGrounded = True
    for n in ST:
        g[n].isGrounded = True
    JD = adsk.fusion.JointDirections
    ax = {'x': JD.XAxisJointDirection, 'y': JD.YAxisJointDirection, 'z': JD.ZAxisJointDirection}
    sk = root.sketches.add(root.xYConstructionPlane)
    sk.name = 'Joint points'
    out = {}
    for kind, name, a, b, pt, axis, lim in T.JOINTS:
        if a in ST or b in ST:                                 # the springs stand still, see springs.py
            continue
        if isinstance(axis, str):
            gp = adsk.fusion.JointGeometry.createByPoint(sk.sketchPoints.add(fx.P3(*[v / 10 for v in pt])))
        else:                                                  # a slide along any direction (spring guides): the joint lies on a line in the sketch, that is its z axis.
            q = sk.sketchCurves.sketchLines.addByTwoPoints(fx.P3(*[v / 10 for v in pt]), fx.P3(*[(v + 20 * w) / 10 for v, w in zip(pt, axis)]))
            gp = adsk.fusion.JointGeometry.createByCurve(q, adsk.fusion.JointKeyPointTypes.StartKeyPoint)       # (a 'custom direction' stays fixed in space)
            z = gp.primaryAxisVector
            if abs(abs(z.x * axis[0] + z.y * axis[1] + z.z * axis[2]) - 1) > 1e-6:
                raise RuntimeError(f'{name}: the joint does not lie along the line')
        i = root.asBuiltJoints.createInput(g[a], g[b], gp)
        if kind == 'turn':
            i.setAsRevoluteJointMotion(ax[axis])
        else:
            i.setAsSliderJointMotion(ax[axis] if isinstance(axis, str) else JD.ZAxisJointDirection)
        j = root.asBuiltJoints.add(i)
        j.name = name
        if lim and kind == 'slide':
            q = j.jointMotion.slideLimits
            q.isMinimumValueEnabled = q.isMaximumValueEnabled = True
            q.minimumValue, q.maximumValue = lim[0] / 10, lim[1] / 10
        out[name] = j
    sk.isVisible = False
    V = adsk.core.ValueInput.createByString
    for name, a, b, va, vb, rev in T.LINKS:
        i = root.motionLinks.createInput(out[a], out[b])
        i.valueOne, i.valueTwo, i.isReversed = V(va), V(vb), rev
        root.motionLinks.add(i).name = name
    print('joints', len(out), 'links', len(T.LINKS))


def place(opening):
    """puts every group exactly where the table says, without the joint solver. Also brings back an arm that flipped over"""
    from frames import inverse, mul
    want, first, g = T.groups(opening), T.groups(T.OPENINGS[0]), _group_occ()
    occ, mats = [], []
    for n, f in want.items():
        if n in g and n not in ST and not g[n].isGrounded:                     # the parts were placed at the first opening inside a group that sat at the origin
            occ.append(g[n])
            mats.append(fx.matrix(*mul(f, inverse(first[n]))))
    if not fx.design().rootComponent.transformOccurrences(occ, mats, True):
        raise RuntimeError('cannot place the groups')
    _now[0] = opening
    springs(opening)
    fx.adsk.doEvents()


def springs(opening):
    """shows the springs that belong to this opening. At an opening without springs of its own none is shown"""
    for n, o in _group_occ().items():
        if n in ST:
            for c in (o.component.occurrences.item(i) for i in range(o.component.occurrences.count)):
                c.isLightBulbOn = float(c.component.name.rsplit(' at ', 1)[1]) == float(opening)


_now = [None]                                                  # opening of the last pose


def _own_values():
    """joints with a value of their own, because no fixed ratio ties them to the drive (the cam): [(name, function)]"""
    from joints import Mechanism
    m = Mechanism(groups=lambda o: {k: f for k, f in T.groups(o).items() if k not in ST}, openings=T.OPENINGS, strict=False)
    return [(j.name, j.value) for j in m.free() if j.name != T.DRIVE[0]]


def _set(j, v):
    import math
    if j.jointMotion.objectType.endswith('SliderJointMotion'):
        j.jointMotion.slideValue = v / 10
    else:
        j.jointMotion.rotationValue = math.radians(v)


def pose(opening, quiet=False, step=10.0):
    """drives the assembly through its joints to an opening, in small steps (closed loops can flip over in a big step),
    and compares every part with the table; returns the worst error in mm (loops: the solver is good to about 0.1 mm)"""
    import math
    root = fx.design().rootComponent
    name, fn = T.DRIVE
    js = {q.name: q for q in root.asBuiltJoints}
    also = _own_values()
    a = T.OPENINGS[0] if _now[0] is None else _now[0]
    n = max(1, math.ceil(abs(opening - a) / step))
    for k in range(1, n + 1):
        o = a + (opening - a) * k / n
        for m, fm in [(name, fn)] + also:
            _set(js[m], fm(o))
    _now[0] = opening
    springs(opening)
    fx.adsk.doEvents()
    return errors(opening, quiet)


def errors(opening, quiet=False):
    """worst distance of any part from the table, per group, for the pose the assembly is in"""
    from frames import mul
    want = T.groups(opening)
    err = {}
    for gname, o in _group_occ().items():
        if gname not in want or gname in ST:
            continue
        left = [(p, mul(want[gname], _local(p, f))) for g, p, f, _ in T.CH if g == gname]
        e = 0.0
        for c in o.childOccurrences:
            same = [(_off(c.transform2, w), i) for i, (p, w) in enumerate(left) if p == c.component.name]
            if not same:
                raise RuntimeError(f'{c.component.name} is not in the table for {gname}')
            b = min(same)
            left.pop(b[1])
            e = max(e, b[0], _shift(c))
        if left:
            raise RuntimeError('missing parts %s' % [q[0] for q in left])
        err[gname] = round(e, 3)
    if not quiet:
        print('opening %.1f' % opening, err)
    return max(err.values())


def clashes(limit=0.5):
    """Fusion's own interference check for the pose the assembly is in, compared with the FITS list of the table"""
    import fnmatch
    import adsk.core
    d = fx.design()
    root = d.rootComponent
    col = adsk.core.ObjectCollection.create()
    top = [root.occurrences.item(i) for i in range(root.occurrences.count)]
    for o in top if len(top) > 1 else top[0].childOccurrences:                     # one group only (nothing moves): Fusion wants at least two things to compare
        if o.component.name not in ST:
            col.add(o)
    for o in top:
        for c in o.childOccurrences if o.component.name in ST else ():             # of the springs only the visible one
            if c.isLightBulbOn:
                col.add(c)
    inp = d.createInterferenceInput(col)
    inp.areCoincidentFacesIncluded = False
    res = d.analyzeInterference(inp)

    part_of = lambda o: next((q for q in (w.rsplit(':', 1)[0] for w in o.fullPathName.split('+')) if q in T.PARTS), None)
    inside = {}                                    # Fusion often gives the body without its place, then the component tells the part
    for i in range(root.allOccurrences.count):
        o = root.allOccurrences.item(i)
        inside.setdefault(o.component.id, part_of(o))

    def owner(ent):
        o, c = ent.assemblyContext, ent.parentComponent
        return ((part_of(o) if o else inside.get(c.id)) or c.name).split(' at ')[0]
    why = lambda a, b: next((w for x, y, w in T.FITS if (fnmatch.fnmatch(a, x) and fnmatch.fnmatch(b, y)) or (fnmatch.fnmatch(b, x) and fnmatch.fnmatch(a, y))), None)
    out = {}
    for i in range(res.count):
        r = res.item(i)
        k = tuple(sorted((owner(r.entityOne), owner(r.entityTwo))))
        v = r.interferenceBody.volume * 1000
        if k[0] != k[1]:
            out[k] = max(out.get(k, 0), v)
    bad = {k: v for k, v in out.items() if v >= limit and not why(*k)}
    for k, v in sorted(bad.items(), key=lambda q: -q[1]):
        print(f'   CLASH {k[0]} <> {k[1]}: {v:.1f} mm3')
    print('pairs', len(out), 'clashes', len(bad))
    return bad


def new_document(project='Cobot Gripper'):
    """a new document for this gripper, saved in the project folder (project=None: unsaved, for tests); does nothing when one is open already"""
    import adsk.core
    for d in fx.app.documents:
        if d.name.startswith(T.DOC):
            d.activate()
            return d
    pr = project and next(p for p in fx.app.data.dataProjects if p.name == project)
    d = fx.app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    des = fx.adsk.fusion.Design.cast(fx.app.activeProduct)
    des.designType = fx.adsk.fusion.DesignTypes.ParametricDesignType
    des.fusionUnitsManager.distanceDisplayUnits = fx.adsk.fusion.DistanceUnits.MillimeterDistanceUnits
    if pr:
        d.saveAs(T.DOC, pr.rootFolder, 'created', '')
    else:
        fx.DOC_NAME = T.DOC = d.name
    return d
