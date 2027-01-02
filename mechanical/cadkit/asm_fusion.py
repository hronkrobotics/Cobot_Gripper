"""Builds a gripper in Fusion from its table.py: native parts, groups, joints, motion links, materials, colours.

Extra entries in table.py for Fusion:
    DOC      name of the Fusion document
    JOINTS   [('slide'|'turn', name, moving group, fixed group, (x, y, z) at the first opening, 'x'|'y'|'z', (low, high) or None), ...]
    LINKS    [(name, joint 1, joint 2, 'value 1', 'value 2', reversed), ...]
    DRIVE    (joint name, function opening -> joint value in mm or degrees)
    STOPS    optional: names of turning joints that get end stops at their limits (slides always get them)
Use from Fusion:
    import sys; sys.path.insert(0, r'...\\mechanical\\cadkit')
    import asm_fusion as f; f.open_table('rail'); f.parts('Spine Plate', ...); f.bought(); f.build(); f.lock_parts(); f.joints(); f.moving(); f.pose(70)
moving() makes the hand move as a whole when somebody drags it: springs of many small pieces, the cam, end stops. Its numbers come from springs.py.
"""
import importlib
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
MECH = os.path.dirname(HERE)
T = None
fx = None
GRIP = None
SP, ST, PIECE = None, set(), {}
HELP = 'hidden cam helper'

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
    ST = SP.stretched(T)                           # groups with a spring: many small pieces that slide along the spring, see moving()
    PIECE.clear()
    for s in (SP.data(GRIP) or {'springs': []})['springs']:
        vol = sum(s['volume'][k] for k, _, _ in s['pieces'])
        for k in s['volume']:
            d = T.PARTS[SP.piece(s['part'], k)] = dict(T.PARTS[s['part']], step=f"{s['part']}_{k}.step")
            PIECE[SP.piece(s['part'], k)] = s['part']
            if d.get('g'):                         # all pieces together weigh what the spring weighs
                d['g'] *= s['volume'][k] / vol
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


# The makers' own CAD files, for a private Fusion file (never publish them). Same origin and axes as our own model of that part.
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
    for p in dict.fromkeys(q for g, p, _, _ in T.CH for q in ([n for n, w in PIECE.items() if w == p] if g in ST else [p])):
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
    gf, gocc = {g: f for g, f in T.groups(T.OPENINGS[0]).items() if g not in ST}, {}              # the springs follow in moving()
    for i in reversed(range(root.occurrences.count)):
        if root.occurrences.item(i).component.name in gf:
            raise RuntimeError('assembly is already there, call unbuild() first')
    for g in gf:
        o = root.occurrences.addNewComponent(fx.matrix(*I))
        _name(o.component, g)
        gocc[g] = o
    for grp, part, f, _ in T.CH:
        if grp in ST:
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
    print('placed', sum(c[0] in gf for c in T.CH), 'parts in', len(gf), 'groups')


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
        if c == d.rootComponent or c.name in ST or c.name == HELP:         # their pieces have to slide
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
    JD = adsk.fusion.JointDirections
    ax = {'x': JD.XAxisJointDirection, 'y': JD.YAxisJointDirection, 'z': JD.ZAxisJointDirection}
    sk = root.sketches.add(root.xYConstructionPlane)
    sk.name = 'Joint points'
    out, ends = {}, {}
    if getattr(T, 'STOPS', ()):                                # the whole travel in the table
        from joints import Mechanism
        ends = {q.name: q.limits for q in Mechanism(groups=T.groups, openings=T.OPENINGS, strict=False).joints if q.name in T.STOPS}
        if len(ends) != len(T.STOPS):
            raise RuntimeError('no such joint for an end stop: ' + str(T.STOPS))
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
        if name in ends:
            q = j.jointMotion.rotationLimits
            q.minimumValue, q.maximumValue = math.radians(ends[name][0] - .05), math.radians(ends[name][1] + .05)
            q.isMinimumValueEnabled = q.isMaximumValueEnabled = True
        out[name] = j
    sk.isVisible = False
    V = adsk.core.ValueInput.createByString
    for name, a, b, va, vb, rev in T.LINKS:
        i = root.motionLinks.createInput(out[a], out[b])
        i.valueOne, i.valueTwo, i.isReversed = V(va), V(vb), rev
        root.motionLinks.add(i).name = name
    print('joints', len(out), 'links', len(T.LINKS))


def _want(opening):
    """frames of all groups at an opening. The cam stands where the hidden helper holds it, that is up to a degree beside the table (rollers 0.1 mm)"""
    want, D = dict(T.groups(opening)), SP.data(GRIP) or {}
    h = D.get('helper')
    if h and fx.design().rootComponent.occurrences.itemByName(HELP + ':1'):
        from frames import mul
        from joints import turn_frame
        _, _, a, _, pt, axis, _ = next(j for j in T.JOINTS if j[1] == h['cam'])
        want[a] = mul(turn_frame({'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[axis], SP.helper_cam(h, _slide_of(h['slide'], opening)), pt), T.groups(T.OPENINGS[0])[a])
    return want


def _slide_of(name, opening):
    """how far a slide of the table has moved since the first opening, mm: from the length of the spring on it"""
    D = SP.data(GRIP)
    s = next(q for q in D['springs'] if q['slide'] == name)
    return s['sign'] * (_length(s, opening) - s['lengths'][0])


def _length(s, opening):
    return s['lengths'][0] * SP.scales(T.groups(opening)[s['group']])[2] / SP.scales(T.groups(T.OPENINGS[0])[s['group']])[2]


def _value(name, opening):
    """how far a joint of the table has moved since the first opening, mm or degrees"""
    from frames import inverse, mul
    from joints import dot, rotvec
    kind, _, a, b, _, axis, _ = next(j for j in T.JOINTS if j[1] == name)
    g0, g1 = T.groups(T.OPENINGS[0]), T.groups(opening)
    axis = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}.get(axis, axis) if isinstance(axis, str) else axis
    m = mul(inverse(mul(g1[b], inverse(g0[b]))), mul(g1[a], inverse(g0[a])))
    return dot(rotvec(m) if kind == 'turn' else m[0], axis)


def _pieces(opening):
    """places of all spring pieces and of the two hidden bars at an opening: {(group, number): frame}"""
    from frames import at, inverse, mul
    from joints import turn_frame
    D, out, g0, g1 = SP.data(GRIP), {}, T.groups(T.OPENINGS[0]), T.groups(opening)
    for s in D['springs']:
        go = {k: mul(g1[s[k]], inverse(g0[s[k]])) for k in ('base', 'far')}
        way = s['ratio'] * _value(s['follows'], opening)
        for i, (k, w, share) in enumerate(s['pieces']):
            end = share > 1 - 1e-6
            d = 0 if end else share * way
            out[s['group'], i] = mul(go['far' if end else 'base'], (tuple(a + d * b for a, b in zip(w[0], w[3])),) + tuple(map(tuple, w[1:])))
    h = D.get('helper')
    if h:
        was, now = _bars(h, T.OPENINGS[0]), _bars(h, opening)
        turn = lambda c, e: math.degrees(math.atan2(c[2][0] - c[e][0], c[2][2] - c[e][2]))
        for e in (0, 1):
            out[HELP, e] = mul(at(*(q - p for p, q in zip(was[e], now[e]))), turn_frame((0, 1, 0), turn(now, e) - turn(was, e), was[e]))          # turned about its end, then carried along
    return out


def _bars(h, opening):
    """where the two hidden bars are: end on the tube, end on the post, corner between them"""
    from frames import apply, inverse, mul
    s = next(q for q in SP.data(GRIP)['springs'] if q['slide'] == h['slide'])
    ends = [apply(mul(T.groups(opening)[a], inverse(T.groups(T.OPENINGS[0])[a])), next(j[4] for j in T.JOINTS if j[2] == a and j[0] == 'turn')) for a in (s['base'], s['far'])]
    far, side = math.dist(*ends), h['length'] - _slide_of(h['slide'], opening)
    u = [(b - a) / far for a, b in zip(*ends)]
    S = tuple(a + (far - side) * k for a, k in zip(ends[0], u))
    x = (h['short'] ** 2 - h['long'] ** 2 + side ** 2) / (2 * side)
    y = math.sqrt(max(h['short'] ** 2 - x * x, 0))
    return S, ends[1], tuple(a + x * k + y * m for a, k, m in zip(S, u, (u[2], 0, -u[0])))


def place(opening):
    """puts every group exactly where the table says, without the joint solver. Also brings back an arm that flipped over"""
    from frames import inverse, mul
    want, first, g, root = _want(opening), T.groups(T.OPENINGS[0]), _group_occ(), fx.design().rootComponent
    occ, mats = [], []
    for n, f in want.items():
        if n in g and n not in ST and not g[n].isGrounded:                     # the parts were placed at the first opening inside a group that sat at the origin
            occ.append(g[n])
            mats.append(fx.matrix(*mul(f, inverse(first[n]))))
    if PIECE:
        for (n, i), w in _pieces(opening).items():
            if n in g and g[n].childOccurrences.count > i and not g[n].childOccurrences.item(0).component.name.startswith(tuple(f'{q} at ' for q in PIECE.values())):
                occ.append(g[n].childOccurrences.item(i))
                mats.append(fx.matrix(*w))
    if not root.transformOccurrences(occ, mats, True):
        raise RuntimeError('cannot place the groups')
    _now[0] = opening
    fx.adsk.doEvents()


def moving(part=None, only=None):
    """makes the hand move as a whole when somebody drags a finger. Works on a finished assembly, also on an older one with stiff springs. Hand closed first: place(first opening).
    part: only 'springs', 'cam' or 'ties' (of the spring `only`), for a program that must answer in between"""
    import adsk.core
    import adsk.fusion
    from frames import I
    d, root, D = fx.design(), fx.design().rootComponent, SP.data(GRIP)
    V, JD = adsk.core.ValueInput.createByString, adsk.fusion.JointDirections
    if D is None:                                  # OLGA Iris: its springs turn, nothing gets longer
        print('no spring that gets longer, joints() already moves the hand')
        return
    if part in (None, 'springs'):
        bought()
        for s in D['springs']:
            old = _group_occ().get(s['group'])
            if old:
                old.deleteMe()
            o = root.occurrences.addNewComponent(fx.matrix(*I))
            _name(o.component, s['group'])
            for k, w, _ in s['pieces']:
                o.component.occurrences.addExistingComponent(comp_named(SP.piece(s['part'], k)), fx.matrix(*w)).isGroundToParent = False      # Fusion pins the first one
            o.isGrounded = True
        keep = {root.occurrences.item(i).component.id for i in range(root.occurrences.count) if root.occurrences.item(i).component.name not in PIECE}
        for i in reversed(range(root.occurrences.count)):
            if root.occurrences.item(i).component.id not in keep:
                root.features.removeFeatures.add(root.occurrences.item(i))
        print('spring pieces', sum(len(s['pieces']) for s in D['springs']))
    g = _group_occ()
    js = {q.name: q for q in root.asBuiltJoints}

    def line(sk, a, b):
        q = sk.sketchCurves.sketchLines.addByTwoPoints(*(fx.P3(*[v / 10 for v in p]) for p in (a, b)))
        return adsk.fusion.JointGeometry.createByCurve(q, adsk.fusion.JointKeyPointTypes.StartKeyPoint)

    def tie(name, a, b, va, vb, turned):
        i = root.motionLinks.createInput(a, b)
        i.valueOne, i.valueTwo, i.isReversed = V(va), V(vb), turned
        root.motionLinks.add(i).name = name
    if part in (None, 'ties'):
        sk = root.sketches.add(root.xZConstructionPlane)
        sk.name = 'Spring lines'
        for s in D['springs']:
            w = s['pieces'][0][1]
            gp = _along(sk, w)
            if only and s['group'] != only:
                continue
            for n, (k, _, share) in enumerate(s['pieces']):
                me, name = g[s['group']].childOccurrences.item(n), f"{s['group']} {n + 1}"
                stiff = share < 1e-6 or share > 1 - 1e-6
                i = root.asBuiltJoints.createInput(me, g[s['far'] if share > .5 and stiff else s['base']], None if stiff else gp)
                if stiff:
                    i.setAsRigidJointMotion()
                else:
                    i.setAsSliderJointMotion(JD.ZAxisJointDirection)
                j = root.asBuiltJoints.add(i)
                j.name = name
                if not stiff:
                    unit = 'deg' if 'Revolute' in js[s['follows']].jointMotion.objectType else 'mm'
                    tie(name + ' follows', js[s['follows']], j, f'1 {unit}', f"{share * abs(s['ratio']):.6f} mm", s['ratio'] < 0)
        sk.isVisible = False
        print('spring pieces tied')
    h = D.get('helper')
    if h and part in (None, 'cam'):
        o = root.occurrences.addNewComponent(fx.matrix(*I))
        _name(o.component, HELP)
        o.component.description = 'Holds no solids. It turns the cam by the true curve of the grooves when you drag a finger, see mechanical/cadkit/springs.py'
        for n in ('bar on the tube', 'bar on the post'):
            q = o.component.occurrences.addNewComponent(fx.matrix(*I))
            q.component.name, q.isGroundToParent = n, False             # Fusion pins the first one in a group
        o.isGrounded = True
        s = next(q for q in D['springs'] if q['slide'] == h['slide'])
        one, two = (o.childOccurrences.item(i) for i in range(2))
        S, Q, C = _bars(h, T.OPENINGS[0])
        sk = root.sketches.add(root.xYConstructionPlane)
        sk.name = 'Cam helper points'
        for name, a, b, pt in (('helper bar on the tube', one, g[s['base']], S), ('helper bar on the post', two, g[s['far']], Q), ('helper corner', one, two, C)):
            i = root.asBuiltJoints.createInput(a, b, adsk.fusion.JointGeometry.createByPoint(sk.sketchPoints.add(fx.P3(*[v / 10 for v in pt]))))
            i.setAsRevoluteJointMotion(JD.YAxisJointDirection)
            corner = root.asBuiltJoints.add(i)
            corner.name = name
        sk.isVisible = False
        tie('cam follows the arms', js[h['cam']], corner, f"{h['gear']:.5f} deg", '1 deg', False)
        for n, high in ((h['arm'], h['arm_open']), (h['cam'], h['cam_open'] + 1)):
            q = js[n].jointMotion.rotationLimits
            q.minimumValue, q.maximumValue = math.radians(-.05), math.radians(high + .05)
            q.isMinimumValueEnabled = q.isMaximumValueEnabled = True
            if not (q.isMinimumValueEnabled and q.isMaximumValueEnabled):
                print('   no end stop at', n)
        print('cam tied to the arms')


def _along(sk, w):
    """joint geometry on the axis of a frame, drawn in the sketch"""
    import adsk.fusion
    a, b = (sk.modelToSketchSpace(fx.P3(*[(p + k * q) / 10 for p, q in zip(w[0], w[3])])) for k in (0, 20))
    q = sk.sketchCurves.sketchLines.addByTwoPoints(a, b)
    gp = adsk.fusion.JointGeometry.createByCurve(q, adsk.fusion.JointKeyPointTypes.StartKeyPoint)
    z = gp.primaryAxisVector
    if z.x * w[3][0] + z.y * w[3][1] + z.z * w[3][2] < 1 - 1e-6:
        raise RuntimeError('the joint does not lie along the spring')
    return gp


_now = [None]                                                  # opening of the last pose


def _own_values():
    """joints with a value of their own, because no fixed ratio ties them to the drive (the cam): [(name, function)]"""
    from joints import Mechanism
    m = Mechanism(groups=lambda o: {k: f for k, f in T.groups(o).items() if k not in ST}, openings=T.OPENINGS, strict=False)
    return [(j.name, j.value) for j in m.free() if j.name != T.DRIVE[0]]


def _set(j, v):
    if j.jointMotion.objectType.endswith('SliderJointMotion'):
        j.jointMotion.slideValue = v / 10
    else:
        j.jointMotion.rotationValue = math.radians(v)


def pose(opening, quiet=False, step=10.0):
    """drives the assembly through its joints to an opening, in small steps (closed loops can flip over in a big step),
    and compares every part with the table; returns the worst error in mm (loops: the solver is good to about 0.1 mm)"""
    root = fx.design().rootComponent
    name, fn = T.DRIVE
    js = {q.name: q for q in root.asBuiltJoints}
    also = _own_values()
    if HELP in _group_occ():                                                   # the arms turn the cam here, and Fusion only takes this arm (or the cam) as the drive
        name, also = SP.data(GRIP)['helper']['arm'], []
        fn = lambda o: _value(name, o)
    a = T.OPENINGS[0] if _now[0] is None else _now[0]
    n = max(1, math.ceil(abs(opening - a) / step))
    for k in range(1, n + 1):
        o = a + (opening - a) * k / n
        for m, fm in [(name, fn)] + also:
            _set(js[m], fm(o))
    _now[0] = opening
    fx.adsk.doEvents()
    return errors(opening, quiet)


def errors(opening, quiet=False):
    """worst distance of any part from the table, per group, for the pose the assembly is in"""
    from frames import mul
    want = _want(opening)
    err = {}
    if PIECE:
        for (n, i), w in _pieces(opening).items():
            if n in _group_occ():
                err[n] = max(err.get(n, 0), round(_off(_group_occ()[n].childOccurrences.item(i).transform2, w), 3))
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
        if o.component.name not in ST and o.component.name != HELP:
            col.add(o)
    for o in top:
        for c in o.childOccurrences if o.component.name in ST else ():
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
        n = (part_of(o) if o else inside.get(c.id)) or c.name
        return PIECE.get(n, n)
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
