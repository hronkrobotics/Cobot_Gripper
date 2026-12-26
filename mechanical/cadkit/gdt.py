"""Geometric dimensioning and tolerancing (ASME Y14.5-2018) for drawing.py. How to write the entries: DRAWINGS.md, chapter "GD&T".

Three jobs: find the feature that an entry speaks of in the CAD (Finder), check the entry against the rules of the standard (Scheme), put the
symbols on paper where they cover nothing (place). Inspect makes the inspection sheet of a printed part. drawing.py starts everything, it sets D to itself."""
import copy
import math
import os
import re
import time

import numpy as np

D = None                                                                  # the module drawing.py, set by its main()
STANDARD = 'GD&T per ASME Y14.5-2018'
LAYER = 0.2


class GdtError(ValueError):
    pass


# ============================================================================ the 12 characteristics
# name: (group, sentence for the reader)
CHARS = {
    'straightness': ('form', 'each line of the surface, or the axis, lies in a zone of this width'),
    'flatness': ('form', 'the whole face lies between two flat planes this far apart'),
    'circularity': ('form', 'every cross section lies between two circles, one inside the other, this far apart'),
    'cylindricity': ('form', 'the whole round surface lies between two cylinders, one inside the other, this far apart'),
    'profile_line': ('profile', 'each cross section stays in a band of this width round the shape of the STEP file'),
    'profile_surface': ('profile', 'the surface stays in a band of this width round the exact shape, half of it on each side'),
    'angularity': ('orientation', 'the tilted feature stays in a zone of this width at the exact angle to the datum'),
    'perpendicularity': ('orientation', 'square to the datum, inside a zone of this width'),
    'parallelism': ('orientation', 'parallel to the datum, inside a zone of this width'),
    'position': ('location', 'the axis or middle plane stays in a zone of this size round its exact place. Measured offset: at most half the number'),
    'circular_runout': ('runout', 'turn the part on the datum axis: a gauge on the surface moves by this much at most, at each place'),
    'total_runout': ('runout', 'turn the part on the datum axis and move the gauge along the surface: it moves by this much at most in all'),
}
ALIAS = {'profile': 'profile_surface', 'profile_of_a_surface': 'profile_surface', 'profile_of_a_line': 'profile_line', 'runout': 'circular_runout', 'roundness': 'circularity', 'squareness': 'perpendicularity', 'true_position': 'position'}
TITLES = {k: k.replace('_', ' ').replace('profile line', 'profile of a line').replace('profile surface', 'profile of a surface') for k in CHARS}
LETTERS = 'ABCDEFGHJKLMNPRTUVWXYZ'                                        # I, O and Q are not allowed as datum letters
KEYS = dict(gdt=('datums', 'frames', 'basic', 'general', 'measure', 'zero', 'mirror'),
            datums=('letter', 'on', 'size', 'n', 'what', 'how', 'm', 'view', 'note', 'with_frame'),
            frames=('on', 'n', 'size', 'char', 'zone', 'mod', 'refs', 'dia', 'lower', 'also', 'around', 'note', 'm', 'view'),
            lower=('zone', 'mod', 'refs', 'dia'), also=('char', 'zone', 'mod', 'refs', 'dia', 'lower'),
            basic=('a', 'b', 'along', 'value', 'view', 'm', 'outside'), general=('zone', 'refs', 'mod', 'text', 'm'), measure=('what', 'tool', 'limit', 'fix', 'n'))


def f3(v):
    return D.fmt(v, 3)


def pt3(p):
    return '(' + ', '.join(D.fmt(q, 2) for q in p) + ')'


# ============================================================================ find features in the CAD
class Feature:
    """kind: 'cyl' round hole or shaft, 'width' two parallel walls (slot or tab), 'face' one or more surfaces.
    members: cyl = dict(o axis point next to the zero, d, t0, t1, r, internal, faces), width = dict(p middle, d across, w, internal, faces), face = dict(faces, c, n or None)"""

    def __init__(self, kind, members, name):
        self.kind, self.members, self.name = kind, members, name
        self.key = (kind, frozenset(id(f) for m in members for f in m['faces']))

    @property
    def n(self):
        return len(self.members)

    @property
    def of_size(self):
        return self.kind != 'face'

    @property
    def size(self):
        m = self.members[0]
        return 2 * m['r'] if self.kind == 'cyl' else m['w'] if self.kind == 'width' else None

    def point(self, i=0):
        m = self.members[i]
        return m['o'] + m['d'] * (m['t0'] + m['t1']) / 2 if self.kind == 'cyl' else m['p'] if self.kind == 'width' else m['c']


class Finder:
    """faces of a solid with coordinates in the frame of the part script. R, b bring those into the frame of the solid"""
    TOL = .06

    def __init__(self, shape, R=None, b=None):
        self.R, self.b = np.eye(3) if R is None else np.asarray(R, float), np.zeros(3) if b is None else np.asarray(b, float)
        self.shape, self.faces = shape, list(shape.faces())
        self.info, self.cyls, self.planes = {}, [], []
        for f in self.faces:
            bb = f.bounding_box()
            self.info[id(f)] = (np.array([bb.min.X, bb.min.Y, bb.min.Z]), np.array([bb.max.X, bb.max.Y, bb.max.Z]))
            c = D._cyl(f)
            if c and c[0] == 'cyl':
                _, p, d, t0, t1, r, _, ang, internal = c
                for g in self.cyls:
                    if g['internal'] == internal and abs(g['r'] - r) < .003 and abs(g['d'] @ d) > .99999 and np.linalg.norm(g['o'] - p) < .015 and t0 < g['t1'] + .02 and t1 > g['t0'] - .02:
                        g['t0'], g['t1'], g['ang'] = min(t0, g['t0']), max(t1, g['t1']), g['ang'] + ang
                        g['faces'].append(f)
                        break
                else:
                    self.cyls.append(dict(o=p, d=d, t0=t0, t1=t1, r=r, internal=internal, ang=ang, faces=[f]))
            elif c is None and str(f.geom_type).endswith('PLANE'):
                q = f.center()
                n = f.normal_at(q)
                self.planes.append((f, np.array([q.X, q.Y, q.Z]), np.array([n.X, n.Y, n.Z]), f.area))
        for i in range(len(self.cyls) - 1, -1, -1):                        # pieces that touched only after a third one was added
            a = self.cyls[i]
            for g in self.cyls[:i]:
                if g['internal'] == a['internal'] and abs(g['r'] - a['r']) < .003 and abs(g['d'] @ a['d']) > .99999 and np.linalg.norm(g['o'] - a['o']) < .015 and a['t0'] < g['t1'] + .02 and a['t1'] > g['t0'] - .02:
                    g['t0'], g['t1'], g['ang'] = min(a['t0'], g['t0']), max(a['t1'], g['t1']), g['ang'] + a['ang']
                    g['faces'] += a['faces']
                    self.cyls.pop(i)
                    break

    def into(self, p):
        return self.R @ np.asarray(p, float) + self.b

    def back(self, p):
        return self.R.T @ (np.asarray(p, float) - self.b)

    def gap(self, p, f):
        """distance of a point to a face, quick no for far ones"""
        lo, hi = self.info[id(f)]
        q = np.maximum(np.maximum(lo - p, p - hi), 0)
        if (q ** 2).sum() > .5:
            return math.sqrt((q ** 2).sum())
        from build123d import Vertex
        return f.distance_to(Vertex(*map(float, p)))

    # ---- words for messages and lists
    def say_cyl(self, g):
        a, b = self.back(g['o'] + g['d'] * g['t0']), self.back(g['o'] + g['d'] * g['t1'])
        part = '' if g['ang'] > math.radians(355) else f", {math.degrees(g['ang']):.0f}° of the circle"
        return f"{'hole' if g['internal'] else 'shaft'} Ø{D.pos(2 * g['r'])} from {pt3(a)} to {pt3(b)}{part}"

    def say_plane(self, q):
        f, c, n, a = q
        return f'face with center {pt3(self.back(c))}, normal {pt3(self.R.T @ n)}, {a:.0f} mm2'

    # ---- the "on" of an entry
    def find(self, on):
        """feature for one "on". Raises GdtError with a list of what is near"""
        if on in ('all', ('all',), ['all']):
            return Feature('face', [dict(faces=self.faces, c=np.zeros(3), n=None)], 'the whole part')
        if not isinstance(on, (tuple, list)) or not on or not isinstance(on[0], str):
            raise GdtError(f"on={on!r} is not understood. Write ('face', (x, y, z)), ('hole', (x, y, z), diameter), ('holes', [(x, y, z), ...], diameter), ('axis', (x, y, z), diameter), ('shaft', (x, y, z), diameter), ('slot', (x, y, z), width), ('tab', (x, y, z), width), ('plane', (x, y, z)), ('faces', [(x, y, z), ...]) or ('group', [on, on, ...])")
        k, a = on[0], on[1] if len(on) > 1 else None
        size = on[2] if len(on) > 2 else None
        isp = lambda p: isinstance(p, (tuple, list)) and len(p) == 3 and all(isinstance(v, (int, float, np.floating)) for v in p)
        if k in ('hole', 'shaft', 'axis', 'slot', 'tab', 'face', 'plane') and not isp(a):
            raise GdtError(f"on={on!r}: after '{k}' comes one point (x, y, z)" + (", for several points use 'holes' or 'faces'" if k in ('hole', 'face') else ''))
        if k in ('holes', 'shafts', 'slots', 'tabs', 'faces', 'group') and (not isinstance(a, (tuple, list)) or not a or (k != 'group' and not all(map(isp, a)))):
            raise GdtError(f"on={on!r}: after '{k}' comes a list" + (' of points (x, y, z)' if k != 'group' else ' of other "on" entries'))
        if k == 'group':
            fs = [self.find(q) for q in a]
            if len({f.kind for f in fs}) > 1 or (fs[0].of_size and np.ptp([f.size for f in fs]) > .02):
                raise GdtError(f'on={on!r}: a group must hold features of one kind and one size, here ' + ', '.join(f.name for f in fs))
            return Feature(fs[0].kind, [m for f in fs for m in f.members], ', '.join(f.name for f in fs))
        if k in ('holes', 'shafts', 'slots', 'tabs'):
            fs = [self.find((k[:-1], p, *([size] if size else []))) for p in a]
            if np.ptp([f.size for f in fs]) > .02:
                raise GdtError(f'on={on!r}: these features do not have one size: ' + ', '.join(f'{f.name}' for f in fs))
            ms = [m for f in fs for m in f.members]
            if len({id(m['faces'][0]) for m in ms}) < len(ms):
                raise GdtError(f'on={on!r}: two of the points are the same feature')
            return Feature(fs[0].kind, ms, f'{len(ms)}X {fs[0].name.split(" at ")[0]}')
        if k == 'faces':
            fs = [self.find(('face', p)) for p in a]
            if len({f.key for f in fs}) < len(fs):
                raise GdtError(f'on={on!r}: two of the points lie on the same face')
            return Feature('face', [m for f in fs for m in f.members], f'{len(fs)} faces')
        p = self.into(a)
        if k in ('hole', 'shaft', 'axis'):
            return self._round(k, on, p, size)
        if k in ('slot', 'tab'):
            return self._width(k, on, p, size)
        if k in ('face', 'plane'):
            return self._face(k, on, p)
        raise GdtError(f"on={on!r}: '{k}' is not known. Known: hole, holes, axis, shaft, shafts, slot, slots, tab, tabs, face, faces, plane, group, all")

    def _round(self, k, on, p, size):
        off = lambda g: np.linalg.norm((p - g['o']) - g['d'] * ((p - g['o']) @ g['d']))
        along = lambda g: max(g['t0'] - (p - g['o']) @ g['d'], (p - g['o']) @ g['d'] - g['t1'], 0)
        want = [g for g in self.cyls if k == 'axis' or g['internal'] == (k == 'hole')]
        near = lambda: '. Nearest: ' + '; '.join(self.say_cyl(g) for g in sorted(want, key=lambda g: math.hypot(off(g), along(g)) + (.3 * abs(2 * g['r'] - size) if size else 0))[:4])
        hit = [g for g in want if off(g) < self.TOL]
        if k != 'axis':
            hit = [g for g in hit if along(g) < self.TOL]
        if not hit:
            raise GdtError(f'on={on!r}: no round {"shaft" if k == "shaft" else "hole"} has its axis at this point' + ('' if k == 'axis' else ' (the point must lie on the axis, between the two ends)') + near())
        if size:
            fit = [g for g in hit if abs(2 * g['r'] - size) < .021]
            if not fit:
                raise GdtError(f'on={on!r}: at this point there is ' + ' and '.join(self.say_cyl(g) for g in hit[:4]) + f', but nothing with Ø{D.fmt(size)}')
            hit = fit
        if k == 'axis':
            if not size and len({(round(g['r'], 2), g['internal']) for g in hit}) > 1:
                raise GdtError(f"on={on!r}: more than one diameter on this axis, add it: ('axis', point, diameter). There are: " + '; '.join(self.say_cyl(g) for g in hit[:6]))
            hit.sort(key=lambda g: g['t0'])
            return Feature('cyl', hit, f'{len(hit)}X Ø{D.pos(2 * hit[0]["r"])} on one axis')
        if len(hit) > 1:
            raise GdtError(f"on={on!r}: more than one round face at this point, add the diameter: ('{k}', point, diameter). There are: " + '; '.join(self.say_cyl(g) for g in hit[:6]))
        g = hit[0]
        return Feature('cyl', [g], f"{'hole' if g['internal'] else 'round outside'} Ø{D.pos(2 * g['r'])} at {pt3(self.back(g['o'] + g['d'] * (g['t0'] + g['t1']) / 2))}")

    def _width(self, k, on, p, size):
        inside = k == 'slot'
        lim = (size or 80) / 2 + .3
        near = [(q, (q[1] - p) @ q[2]) for q in self.planes]               # signed distance of the plane along its normal: slot walls look at the point (negative)
        near = [(q, s) for q, s in near if abs(s) < lim and (s < 0) == inside and abs(s) > .05]
        near = [(q, s) for q, s in near if abs(self.gap(p, q[0]) - abs(s)) < self.TOL]
        pairs = [(a, b, abs(s) + abs(t)) for i, (a, s) in enumerate(near) for b, t in near[:i] if a[2] @ b[2] < -.99999 and abs(abs(s) - abs(t)) < self.TOL]
        all_w = sorted(pairs, key=lambda q: q[2])
        if size:
            pairs = [q for q in pairs if abs(q[2] - size) < .021]
        if not pairs:
            one = '; '.join(f'{self.say_plane(q)} is {D.fmt(abs(s))} away' for q, s in sorted(near, key=lambda q: abs(q[1]))[:4])
            raise GdtError(f'on={on!r}: no two parallel {"walls" if inside else "outside faces"} with this point in the middle' + (f' and {D.fmt(size)} between them' if size else '') + '. ' + ('Pairs here: ' + ', '.join(D.fmt(q[2]) for q in all_w[:5]) if all_w else f'Near faces: {one}' if one else 'Nothing near'))
        if len({round(q[2], 2) for q in pairs}) > 1 or len(pairs) > 1:
            raise GdtError(f"on={on!r}: more than one pair of faces, add the width: ('{k}', point, width). There are: " + ', '.join(D.fmt(q[2]) for q in all_w[:6]))
        a, b, w = pairs[0]
        d = a[2] if a[2][np.argmax(abs(a[2]))] > 0 else b[2]
        return Feature('width', [dict(p=p + d * (((a[1] - p) @ d) + ((b[1] - p) @ d)) / 2, d=d, w=w, internal=inside, faces=[a[0], b[0]])], f'{"slot" if inside else "width"} {D.pos(w)} at {pt3(on[1])}')

    def _face(self, k, on, p):
        d = sorted(((self.gap(p, f), i) for i, f in enumerate(self.faces)))
        hit = [self.faces[i] for g, i in d if g < self.TOL]
        if not hit:
            say = []
            for g, i in d[:4]:
                q = next((q for q in self.planes if q[0] is self.faces[i]), None)
                c = next((c for c in self.cyls if any(f is self.faces[i] for f in c['faces'])), None)
                say.append(f'{D.fmt(g)} away: ' + (self.say_plane(q) if q else self.say_cyl(c) if c else str(self.faces[i].geom_type).split('.')[-1].lower() + ' face'))
            raise GdtError(f'on={on!r}: this point lies on no face. Nearest: ' + '; '.join(say))
        flat = [q for q in self.planes if any(q[0] is f for f in hit)]
        if len(hit) > 1 and not (len(flat) > 1 and all(abs(q[2] @ flat[0][2]) > .99999 for q in flat) and len(flat) == len(hit)):
            raise GdtError(f'on={on!r}: the point lies on an edge of {len(hit)} faces, move it into the face')
        if flat:
            q = flat[0]
            fs = [q[0]]
            if k == 'plane':
                fs = [o[0] for o in self.planes if o[2] @ q[2] > .99999 and abs((o[1] - q[1]) @ q[2]) < .01]
            return Feature('face', [dict(faces=fs, c=p, n=q[2])], f'flat face at {pt3(on[1])}')
        if k == 'plane':
            raise GdtError(f'on={on!r}: the face at this point is not flat')
        return Feature('face', [dict(faces=[hit[0]], c=p, n=None)], f'face at {pt3(on[1])}')

    def listing(self):
        """everything that can be named, in the coordinates of the part script"""
        out = ['round:']
        for g in sorted(self.cyls, key=lambda g: (not g['internal'], -g['ang'] > -3, -g['r'])):
            if g['ang'] > math.radians(100) and g['t1'] - g['t0'] > .3:
                a = self.back(g['o'] + g['d'] * (g['t0'] + g['t1']) / 2)
                out.append(f"   ('{'hole' if g['internal'] else 'shaft'}', {pt3(a)}, {D.pos(2 * g['r'])})      {self.say_cyl(g)}")
        out.append('slots and tabs (pairs of flat faces):')
        rows, seen = [], set()
        for i, a in enumerate(self.planes):
            for b in self.planes[:i]:
                if a[2] @ b[2] < -.99999 and min(a[3], b[3]) > 6:
                    s = (b[1] - a[1]) @ a[2]
                    if abs(s) < .3 or abs(s) > 60:
                        continue
                    la, ha = self.info[id(a[0])]
                    lb, hb = self.info[id(b[0])]
                    lo, hi = np.maximum(la, lb), np.minimum(ha, hb)
                    ax = int(np.argmax(abs(a[2])))
                    if abs(a[2][ax]) < .9999 or any(hi[j] - lo[j] < .5 for j in range(3) if j != ax):
                        continue
                    m = (lo + hi) / 2
                    m[ax] = (a[1][ax] + b[1][ax]) / 2
                    k = 'slot' if s > 0 else 'tab'
                    on = (k, tuple(float(q) for q in np.round(self.back(m), 2) + 0.0), round(float(abs(s)), 3))
                    try:
                        self.find(on)
                    except GdtError:
                        continue
                    if (k, *on[1], on[2]) not in seen:
                        seen.add((k, *on[1], on[2]))
                        rows.append((abs(s), f'   {on!r}'))
        for k in ('slot', 'tab'):
            out += [r for _, r in sorted(q for q in rows if f"('{k}'" in q[1])[:30 if k == 'slot' else 15]] or [f'   no {k}']
        out.append('flat faces, the biggest first:')
        for q in sorted(self.planes, key=lambda q: -q[3])[:40]:
            p = self.on_face(q[0])
            if p is not None:
                out.append(f"   ('face', {pt3(self.back(p))})      normal {pt3(self.R.T @ q[2])}, {q[3]:.0f} mm2")
        return '\n'.join(out)

    def on_face(self, f):
        """a point well inside a flat face"""
        import shapely.geometry as G
        n = f.normal_at(f.center())
        n = np.array([n.X, n.Y, n.Z])
        u = np.cross(n, (1, 0, 0) if abs(n[0]) < .9 else (0, 1, 0)); u /= np.linalg.norm(u)
        v = np.cross(n, u)
        ring = lambda w: [((q := np.array([p.X, p.Y, p.Z])) @ u, q @ v) for e in D._ordered(w) for p in e]
        try:
            pg = G.Polygon(ring(f.outer_wire()), [ring(w) for w in f.inner_wires()]).buffer(0)
            for k in (3, 1.5, .7, .3, .1, 0):
                s = pg.buffer(-k)
                if not s.is_empty:
                    q = s.representative_point()
                    c = f.center()
                    h = np.array([c.X, c.Y, c.Z]) @ n
                    return u * q.x + v * q.y + n * h
        except Exception:
            return None


# ============================================================================ mirror image of a scheme
def mirrored(g, axis='x'):
    """the same scheme for the part mirrored at the plane axis = 0"""
    k = 'xyz'.index(axis)

    def on(q):
        if isinstance(q, (tuple, list)):
            if len(q) == 3 and all(isinstance(v, (int, float)) for v in q):
                return tuple(-v if i == k else v for i, v in enumerate(q))
            if len(q) == 3 and isinstance(q[0], str):
                return (q[0], on(q[1]), q[2])
            return type(q)(on(v) for v in q)
        return q
    g = copy.deepcopy(g)
    for q in list(g.get('datums', ())) + list(g.get('frames', ())):
        q['on'] = on(q['on'])
        if q.get('view'):
            q['view'] = mirrored_view(q['view'], axis)
    for q in g.get('basic', ()):
        q['a'], q['b'] = on(q['a']), on(q['b'])
        if q.get('view'):
            q['view'] = mirrored_view(q['view'], axis)
    return g


def mirrored_view(v, axis='x'):
    if isinstance(v, list):
        return [mirrored_view(q, axis) for q in v]
    if isinstance(v, (tuple, list)):
        return (mirrored_view(v[0], axis), *v[1:])
    v = re.sub(rf'([+-]){axis}\b', lambda m: ('-' if m[1] == '+' else '+') + axis, v)
    m = re.match(rf'\s*{axis}\s*=\s*(-?[\d.]+)(.*)', v)
    if m:
        v = f'{axis}={D.fmt(-float(m[1]), 4)}{m[2]}'
        if 'from' not in v:
            v += f' from -{axis}'
    return v


# ============================================================================ check the entry
def listed(v):
    return [] if v is None else list(v) if isinstance(v, (tuple, list)) else [v]


class Row:
    """one feature control frame"""

    def __init__(self, q, feat, where, S, char=None):
        c = str(q.get('char', char)).strip().lower().replace(' ', '_').replace('-', '_')
        self.char = c = ALIAS.get(c, c)
        if c not in CHARS:
            raise GdtError(f'{where}: char={q.get("char")!r} is not known. Known: ' + ', '.join(CHARS) + ('. ASME Y14.5-2018 has no concentricity and no symmetry any more, use position or runout' if c in ('concentricity', 'coaxiality', 'symmetry') else ''))
        z = q.get('zone')
        if not isinstance(z, (int, float)) or z < 0:
            raise GdtError(f'{where}: zone={z!r} must be a number in mm')
        self.zone, grp = float(z), CHARS[c][0]
        self.mods = []
        for m in listed(q.get('mod')):
            for t in re.sub(r'([PU])\s+(?=\d)', r'\1', str(m).upper().replace(',', ' ')).split():
                r = re.fullmatch(r'P\s*(\d+(?:\.\d+)?)', t)
                if r:
                    self.mods += [('c', 'P'), ('t', D.fmt(float(r[1])))]
                elif re.fullmatch(r'U\d+(\.\d+)?', t):                     # unequal profile zone: this much of it lies outside the material
                    if grp != 'profile' or float(t[1:]) > self.zone:
                        raise GdtError(f'{where}: U belongs to a profile, and the number behind it is not larger than the zone')
                    self.mods += [('c', 'U'), ('t', f3(float(t[1:])))]
                elif t in ('M', 'L', 'F', 'T'):
                    self.mods.append(('c', t))
                elif t not in ('S', 'RFS'):
                    raise GdtError(f"{where}: mod={q.get('mod')!r} is not known. Known: 'M', 'L', 'F' (free state), 'T' (tangent plane), 'P8' (projected 8 mm)")
        has = {t for k, t in self.mods if k == 'c'}
        if has & {'M', 'L'} and not feat.of_size:
            raise GdtError(f'{where}: M or L needs a feature of size (hole, shaft, slot, tab), this is {feat.name}')
        if has & {'M', 'L'} and grp not in ('location', 'orientation') and c != 'straightness':
            raise GdtError(f'{where}: M or L is not allowed with {TITLES[c]}')
        if 'P' in has and not (feat.kind == 'cyl' and feat.members[0]['internal'] and grp in ('location', 'orientation')):
            raise GdtError(f'{where}: a projected zone (P) belongs to the position or squareness of a hole')
        if self.zone == 0 and not has & {'M', 'L'}:
            raise GdtError(f'{where}: a zone of 0 only makes sense with M or L')
        self.refs = []
        for r in listed(q.get('refs')):
            m = re.fullmatch(r'\s*([A-Z](?:\s*-\s*[A-Z])?)\s*(?:\(?([ML])\)?)?\s*', str(r))
            if not m:
                raise GdtError(f"{where}: refs {r!r} is not understood. Write ['A', 'B', 'C(M)'] or 'A-B' for a common datum")
            t = m[1].replace(' ', '')
            for one in t.split('-'):
                if one not in S.letters:
                    raise GdtError(f'{where}: refs name datum {one}, but datums has only ' + (', '.join(sorted(S.letters)) or 'nothing'))
                if m[2] and not S.letters[one].of_size:
                    raise GdtError(f'{where}: {one}({m[2]}) needs a datum of size (hole, shaft, slot, tab), datum {one} is {S.letters[one].name}')
                S.used.add(one)
            self.refs.append([('t', t)] + ([('c', m[2])] if m[2] else []))
        if len(self.refs) > 3:
            raise GdtError(f'{where}: at most three datums')
        if grp == 'form' and self.refs:
            raise GdtError(f'{where}: {TITLES[c]} has no datums, remove refs')
        if grp in ('orientation', 'runout') and not self.refs:
            raise GdtError(f'{where}: {TITLES[c]} needs a datum, add refs')
        if grp == 'location' and not feat.of_size:
            raise GdtError(f'{where}: position belongs to a hole, shaft, slot or tab. For {feat.name} use profile_surface')
        if c in ('circularity', 'cylindricity', 'circular_runout', 'total_runout') and feat.kind == 'width' or c == 'cylindricity' and feat.kind == 'face' and feat.members[0]['n'] is not None:
            raise GdtError(f'{where}: {TITLES[c]} does not go with {feat.name}')
        if c == 'flatness' and feat.kind == 'cyl' or c == 'flatness' and feat.kind == 'face' and feat.members[0]['n'] is None:
            raise GdtError(f'{where}: flatness belongs to a flat face, this is {feat.name}. Round: cylindricity')
        axis = feat.kind == 'cyl' and (grp in ('location', 'orientation') or c == 'straightness' and has & {'M', 'L'})
        self.dia = bool(q.get('dia', axis))
        if grp == 'location' and not self.refs and feat.n < 2:
            raise GdtError(f'{where}: position of one feature needs datums, add refs')
        self.lower = [Row({**l, 'char': c, 'dia': l.get('dia', self.dia)}, feat, f'{where} lower[{i}]', S) for i, l in enumerate(listed(q.get('lower')))]
        if self.lower and c not in ('position', 'profile_surface', 'profile_line'):
            raise GdtError(f'{where}: only position and profile can be composite (lower)')
        for l in self.lower:
            if l.zone >= self.zone:
                raise GdtError(f'{where}: the lower zone {l.zone:g} must be smaller than the upper one {self.zone:g}')

    def cells(self):
        return [([('d', '')] if self.dia else []) + [('t', f3(self.zone))] + self.mods] + self.refs

    def words(self):
        return f"{TITLES[self.char]} {'Ø' if self.dia else ''}{f3(self.zone)}" + ''.join(f' {t}' if k == 't' else f'({t})' for k, t in self.mods) + ''.join(' | ' + ''.join(t if k == 't' else f'({t})' for k, t in r) for r in self.refs)


class Block:
    """everything that hangs on one leader: size, frames, datum letters"""

    def __init__(self, feat):
        self.feat, self.rows, self.letters, self.text, self.around, self.note, self.view, self.m = feat, [], [], None, False, '', None, []
        self.boxed = False


class Scheme:
    def __init__(self, g, finder, tol=None, thread=None, printed=False):
        """tol(d) and thread(feature) give the words of a metal part for a size without its own text"""
        self.F, self.letters, self.used, self.warn = finder, {}, set(), []
        self.g = g
        self.blocks, self.flags = [], []                                  # flags: datum on a flat face, drawn on its line
        self.datums, self.tols = [], {}
        self.printed = printed
        by = {}
        for i, q in enumerate(g.get('datums', ())):
            w = f'datums[{i}]'
            self._keys(q, 'datums', w, ('letter', 'on'))
            l = q['letter']
            if not (isinstance(l, str) and len(l) == 1 and l in LETTERS):
                raise GdtError(f'{w}: letter {l!r} must be one capital letter, not I, O or Q')
            if l in self.letters:
                raise GdtError(f'{w}: datum {l} is there twice')
            f = self._find(q['on'], f'{w} {l}')
            self._count(q, f, f'{w} {l}')
            self.letters[l] = f
            self.datums.append((l, f, q))
            if f.kind == 'face' and q.get('size'):
                raise GdtError(f'{w} {l}: a face has no size')
        self.rows = []
        for i, q in enumerate(g.get('frames', ())):
            w = f'frames[{i}]'
            self._keys(q, 'frames', w, ('on', 'char', 'zone'))
            w += f' {q["char"]}'
            f = self._find(q['on'], w)
            self._count(q, f, w)
            if q.get('around') and f.kind != 'face':
                raise GdtError(f'{w}: around belongs to a profile of a face')
            r = [Row(q, f, w, self)]
            for j, o in enumerate(listed(q.get('also'))):
                self._keys(o, 'also', f'{w} also[{j}]', ('char', 'zone'))
                r.append(Row(o, f, f'{w} also[{j}]', self))
            b = by.get(f.key)
            if b is None:
                b = by[f.key] = Block(f)
                self.blocks.append(b)
            b.rows += r
            self.rows += r
            self._extra(b, q, f, w, tol, thread)
            b.around |= bool(q.get('around'))
        for l, f, q in self.datums:
            if f.of_size:
                b = by.get(f.key)
                if b is None:
                    b = by[f.key] = Block(f)
                    self.blocks.append(b)
                b.letters.append(l)
                self._extra(b, q, f, f'datum {l}', tol, thread)
            elif q.get('with_frame'):                                     # several faces together are the datum: the letter hangs on their frame, not on one of them
                if f.key not in by:
                    raise GdtError(f'datum {l}: with_frame needs a frame with the same "on"')
                by[f.key].letters.append(l)
                by[f.key].m += [k for k in listed(q.get('m')) if k not in by[f.key].m]
                if q.get('view'):                                         # shown again on one of the faces in this view, for the sizes that start there
                    self.flags.append((l, f, {**q, 'm': None}))
            else:
                self.flags.append((l, f, q))
        self.basic = []
        for i, q in enumerate(g.get('basic', ())):
            w = f'basic[{i}]'
            self._keys(q, 'basic', w, ('a', 'b'))
            a, b = self._find(q['a'], w + ' a'), self._find(q['b'], w + ' b')
            n = a.members[0].get('n') if a.kind == 'face' else b.members[0].get('n') if b.kind == 'face' else None
            al = q.get('along')
            v = None
            if al:
                if al not in ('x', 'y', 'z'):
                    raise GdtError(f"{w}: along={al!r}, write 'x', 'y' or 'z' (axes of the part script)")
                v = self.F.R @ np.eye(3)['xyz'.index(al)]
            elif n is not None:
                v = n
            else:
                e = b.point() - a.point()
                if a.kind == 'cyl':
                    e = e - a.members[0]['d'] * (e @ a.members[0]['d'])
                if np.linalg.norm(e) < 1e-3:
                    raise GdtError(f'{w}: a and b lie on one axis, there is no distance')
                v = e / np.linalg.norm(e)
            val = abs((b.point() - a.point()) @ v)
            if q.get('value') is not None and abs(val - q['value']) > .02:
                raise GdtError(f'{w}: value={q["value"]}, but in the CAD it is {f3(val)}')
            if val < .01:
                raise GdtError(f'{w}: the distance is 0')
            self.basic.append(dict(a=a, b=b, v=v, value=val, view=q.get('view'), m=q.get('m'), outside=q.get('outside')))
        self.measure = []
        for i, q in enumerate(g.get('measure', ())):
            if isinstance(q, (tuple, list)):
                if len(q) != 4:
                    raise GdtError(f'measure[{i}]: write (what, with what, limit, if it does not fit)')
                q = dict(zip(('what', 'tool', 'limit', 'fix'), q))
            self._keys(q, 'measure', f'measure[{i}]', ('what', 'tool', 'limit', 'fix'))
            self.measure.append(tuple(str(q[k]) for k in ('what', 'tool', 'limit', 'fix')))
        if any(re.search(r'\bsafe', t, re.I) for m in self.measure for t in m):
            self.warn.append('GDT a line of measure says "safe". Say what was checked instead')
        self.general = None
        o = g.get('general')
        if isinstance(o, dict):
            self._keys(o, 'general', 'general', ('zone',))
            self.general = (Row({**{k: o[k] for k in ('zone', 'refs', 'mod') if k in o}, 'char': 'profile_surface'}, self.F.find('all'), 'general', self), o.get('text', ''), listed(o.get('m')))
        elif o:
            self.general = (None, str(o), [])
        elif printed:
            raise GdtError("general is missing. A printed part needs a general profile: general=dict(zone=0.5, refs=['A', 'B', 'C'])")
        for l in self.letters:
            if l not in self.used:
                self.warn.append(f'GDT datum {l} is defined, but no frame uses it')
        nums = [int(k) for b in self.blocks for k in b.m] + [int(k) for q in self.basic for k in listed(q['m'])] + [int(k) for _, _, q in self.flags for k in listed(q.get('m'))] + [int(k) for k in (self.general[2] if self.general else ())]
        self.numbers = set(nums)
        for k in nums:
            if not 1 <= k <= len(self.measure):
                raise GdtError(f'm={k}: measure has {len(self.measure)} lines, the first one is 1')
        if printed:
            for b in self.blocks:
                if b.rows and not b.m:
                    self.warn.append(f'GDT {b.rows[0].words()} on {b.feat.name}: no line in measure tells how to check it, add m=number')

    def _keys(self, q, kind, w, need):
        if not isinstance(q, dict):
            raise GdtError(f'{w}: must be dict(...)')
        for k in q:
            if k not in KEYS[kind]:
                raise GdtError(f'{w}: unknown field "{k}". Known: {", ".join(KEYS[kind])}')
        for k in need:
            if k not in q:
                raise GdtError(f'{w}: the field "{k}" is missing')

    def _find(self, on, w):
        try:
            return self.F.find(on)
        except GdtError as e:
            raise GdtError(f'{w}: {e}') from None

    @staticmethod
    def _count(q, f, w):
        if q.get('n') is not None and q['n'] != f.n:
            raise GdtError(f'{w}: n={q["n"]}, but on finds {f.n} feature(s): {f.name}')

    def _extra(self, b, q, f, w, tol, thread):
        b.m += [k for k in listed(q.get('m')) if k not in b.m]
        b.note = b.note or q.get('note', '')
        b.view = b.view or q.get('view')
        s = q.get('size')
        if not f.of_size:
            if s:
                raise GdtError(f'{w}: a face has no size')
            if re.fullmatch(r'\d+ SURFACES', b.note or ''):              # several faces that act as one plane: this text stands instead of 3X
                b.text, b.note = b.note, ''
            elif not (b.text or '').endswith('SURFACES'):
                b.text = f'{f.n}X' if f.n > 1 else None
            return
        d = 'Ø' if f.kind == 'cyl' else ''
        if s is None and b.text is not None:
            return
        if s is False:
            b.text = f'{f.n}X' if f.n > 1 else None
            return
        t = ''
        b.boxed = isinstance(s, str) and bool(re.fullmatch(r'\s*\[.*\]\s*', s))      # '[70.5]' = basic size in a box, the limits come from a profile
        if b.boxed:
            s = s.strip()[1:-1]
        if s is not None:
            m = re.fullmatch(r'\s*Ø?\s*(\d+(?:\.\d+)?)\s*(.*)', str(s))
            if not m:
                raise GdtError(f"{w}: size={s!r}, write the size of the CAD and its limits, for example '8.15 +0.1/-0.2'")
            if abs(float(m[1]) - f.size) > .021:
                raise GdtError(f'{w}: size={s!r}, but in the CAD it is {D.pos(f.size)}')
            t = m[2].strip()
            if t:
                old = next((v for k, v in self.tols.items() if abs(k - f.size) < .003), None)
                if old and old != t:
                    self.warn.append(f'GDT Ø or width {D.pos(f.size)} has two different limits: {old} and {t}')
                self.tols[round(f.size, 3)] = t
        words = thread(f) if thread and s is None else None
        if not words:
            t = t or (tol(f.size) if tol else '')
            words = f'{d}{D.pos(f.size)} {t}'.strip()
        b.text = (f'{f.n}X ' if f.n > 1 else '') + words


# ============================================================================ symbols
def _arc(cx, cy, r, a0=0, a1=360, n=40):
    t = np.radians(np.linspace(a0, a1, n))
    return np.c_[cx + r * np.cos(t), cy + r * np.sin(t)]


def symbol(S, char, cx, cy, h, z=5):
    """one of the 12 symbols, drawn with lines, middle at cx, cy. h = height of the letters"""
    L = lambda p: S.line(np.asarray(p, float) * h + (cx, cy), .1 * h, mark=False, z=z)
    C = lambda *a: S.line(_arc(cx, cy, *a), .1 * h, mark=False, z=z)
    t = math.tan(math.radians(30))
    if char == 'straightness':
        L([(-1, 0), (1, 0)])
    elif char == 'flatness':
        L([(-1.05, -.5), (.45, -.5), (1.05, .5), (-.45, .5), (-1.05, -.5)])
    elif char == 'circularity':
        C(.75 * h)
    elif char == 'cylindricity':
        C(.5 * h)
        for s in (-1, 1):                                                 # two lines that touch the circle, 60 degrees
            q = np.array([math.cos(math.radians(150)), math.sin(math.radians(150))]) * .5 * s * -1
            u = np.array([math.cos(math.radians(60)), math.sin(math.radians(60))]) * .85
            L([q - u, q + u])
    elif char in ('profile_line', 'profile_surface'):
        S.line(_arc(cx, cy - .5 * h, h, 0, 180), .1 * h, mark=False, z=z)
        if char == 'profile_surface':
            L([(-1, -.5), (1, -.5)])
    elif char == 'angularity':
        L([(.95 * math.cos(math.radians(30)) * 2 - .95, .95 * math.sin(math.radians(30)) * 2 - .5), (-.95, -.5), (.95, -.5)])
    elif char == 'perpendicularity':
        L([(-.95, -.7), (.95, -.7)]); L([(0, -.7), (0, .8)])
    elif char == 'parallelism':
        for s in (-.32, .32):
            L([(s - .75 * t, -.75), (s + .75 * t, .75)])
    elif char == 'position':
        C(.55 * h)
        L([(-.98, 0), (.98, 0)]); L([(0, -.98), (0, .98)])
    elif char in ('circular_runout', 'total_runout'):
        k = math.sqrt(.5)
        for x in ((-.6,) if char == 'circular_runout' else (-.95, -.2)):
            a, b = np.array([x, -.6]), np.array([x + 1.2, .6])
            L([a, b - .3])
            S.arrow(b * h + (cx, cy), (k, k), .8 * h)
        if char == 'total_runout':
            L([(-.95, -.6), (-.2, -.6)])
    else:
        raise GdtError(char)


def item_width(k, t, h):
    return 1.35 * h if k == 'd' else 1.7 * h if k == 'c' else D.text_width(t, h)


def cell_width(items, h):
    return max(2 * h, sum(item_width(k, t, h) for k, t in items) + .3 * h * (len(items) - 1) + 1.1 * h)


def cell(S, items, x, y, w, h):
    """contents of one compartment, x = left side, y = middle"""
    p = x + (w - sum(item_width(k, t, h) for k, t in items) - .3 * h * (len(items) - 1)) / 2
    for k, t in items:
        q = item_width(k, t, h)
        if k == 'd':
            c = p + q / 2
            S.line(_arc(c, y, .5 * h), .1 * h, mark=False, z=5)
            S.line([(c - .75 * h * .5, y - .75 * h * .866), (c + .75 * h * .5, y + .75 * h * .866)], .1 * h, mark=False, z=5)
        elif k == 'c':
            S.line(_arc(p + q / 2, y, .78 * h), .08 * h, mark=False, z=5)
            S.text(p + q / 2, y, t, .85 * h, 'center', 'center', mark=False)
        else:
            S.text(p, y, t, h, 'left', 'center', mark=False)
        p += q + .3 * h


def frame_size(row, h):
    """(width, height, column widths) of a frame with its lower lines"""
    rows = [row.cells()] + [l.cells() for l in row.lower]
    n = max(len(r) for r in rows)
    cw = [max(cell_width(r[i], h) for r in rows if i < len(r)) for i in range(n)]
    return 2.6 * h + sum(cw), 2 * h * len(rows), cw


def draw_frame(S, row, x, y, h):
    """feature control frame, x, y = upper left corner"""
    w, H, cw = frame_size(row, h)
    rows = [row.cells()] + [l.cells() for l in row.lower]
    s = 2.6 * h
    lw = .1 * h
    symbol(S, row.char, x + s / 2, y - H / 2, h)
    S.line([(x, y), (x + s, y), (x + s, y - H), (x, y - H), (x, y)], lw, mark=False, z=5)
    for i, r in enumerate(rows):
        yy, p = y - 2 * h * i, x + s
        for c, q in zip(r, cw):
            S.line([(p, yy), (p + q, yy), (p + q, yy - 2 * h), (p, yy - 2 * h), (p, yy)], lw, mark=False, z=5)
            cell(S, c, p, yy - h, q, h)
            p += q
    return w, H


def datum_box(S, l, cx, cy, h):
    S.line([(cx - h, cy - h), (cx + h, cy - h), (cx + h, cy + h), (cx - h, cy + h), (cx - h, cy - h)], .1 * h, mark=False, z=5)
    S.text(cx, cy, l, h, 'center', 'center', mark=False)


def triangle(S, tip, n, h):
    """datum triangle: its flat side lies on the feature at tip, it points along n"""
    tip, n = np.asarray(tip, float), np.asarray(n, float)
    t = np.array([-n[1], n[0]])
    S.fill([tip + t * .7 * h, tip - t * .7 * h, tip + n * 1.1 * h])


def balloon(S, k, cx, cy, h):
    S.line(_arc(cx, cy, 1.05 * h), .08 * h, c='.15', mark=False, z=5)
    S.text(cx, cy, str(k), .9 * h, 'center', 'center', bold=True, mark=False)


# ============================================================================ where a feature can be seen
class Seen:
    """visible lines of a view as points, to ask whether a place of the part can be seen there"""

    def __init__(self, v):
        from scipy.spatial import cKDTree
        q = []
        for p in list(v.vis) + list(v.smooth):
            for a, b in zip(p[:-1], p[1:]):
                n = max(1, int(np.linalg.norm(b - a) / .2))
                q.append(a + (b - a) * np.linspace(0, 1, n + 1)[:, None])
        self.t = cKDTree(np.vstack(q))

    def __call__(self, uv, tol=.16):
        return self.t.query(np.atleast_2d(uv))[0] < tol


def samples(f):
    """points and normals on the edges of a face"""
    P, N = [], []
    flat = str(f.geom_type).endswith('PLANE')
    m = f.normal_at(f.center()) if flat else None
    for e in f.edges():
        n = max(3, min(60, int(e.length / .8)))
        for i in range(n):
            p = e.position_at((i + .5) / n)
            try:
                q = m or f.normal_at(p)
            except Exception:
                continue
            P.append((p.X, p.Y, p.Z)); N.append((q.X, q.Y, q.Z))
    return np.array(P).reshape(-1, 3), np.array(N).reshape(-1, 3)


class Places:
    """all places where a leader or a datum triangle may touch a feature, per view"""

    def __init__(self, views, inside):
        self.views, self.inside, self.seen, self.memo = views, inside, {}, {}

    def see(self, v):
        if id(v) not in self.seen:
            self.seen[id(v)] = Seen(v)
        return self.seen[id(v)]

    def get(self, v, feat):
        k = (id(v), feat.key, feat.kind)
        if k not in self.memo:
            self.memo[k] = [t for m in feat.members for t in getattr(self, '_' + feat.kind)(v, m)]
        return self.memo[k]

    def open_to(self, v, p, start=.03):
        """is there only air between this point and the viewer? In a cut view the half that was taken away does not count"""
        from OCP.gp import gp_Dir, gp_Lin, gp_Pnt
        from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
        if not hasattr(v, 'ray'):
            v.ray = IntCurvesFace_ShapeIntersector()
            v.ray.Load((getattr(v, 'solid', None) or v.M.shape).wrapped, 1e-4)
        v.ray.PerformNearest(gp_Lin(gp_Pnt(*map(float, p)), gp_Dir(*map(float, v.N))), start, 1e4)
        return v.ray.NbPnt() == 0

    def kept(self, v, p):
        """in a cut view: does this point lie in the half that is still there? A place in the other half must not get a leader"""
        if getattr(v, 'solid', None) is None:
            return True
        if not hasattr(v, 'front_n'):
            bb = v.solid.bounding_box()
            v.front_n = sum(max(a * n, b * n) for a, b, n in zip((bb.min.X, bb.min.Y, bb.min.Z), (bb.max.X, bb.max.Y, bb.max.Z), v.N))
        return float(np.asarray(p, float) @ v.N) < v.front_n + .06

    def flat2(self, v, P):
        return np.c_[P @ v.X, P @ v.Y]

    def _edges(self, v, faces, want=None):
        """places on faces that stand upright on the paper: runs of visible points with the direction away from the material"""
        out = []
        for f in faces:
            P, N = samples(f)
            if not len(P):
                continue
            ok = abs(N @ v.N) < .05
            if not ok.any():
                continue
            q, n = self.flat2(v, P[ok]), self.flat2(v, N[ok])
            n = n / np.linalg.norm(n, axis=1)[:, None]
            vis = self.see(v)(q)
            if not vis.any():
                continue
            q, n = q[vis], n[vis]
            _, i = np.unique(np.round(q / .3), axis=0, return_index=True)
            q, n, p3 = q[i], n[i], (P[ok][vis][i] + .05 * N[ok][vis][i])
            free = np.array([self.kept(v, p) and self.open_to(v, p) for p in p3])             # the line on paper may belong to something in front
            if not free.any():
                continue
            q, n = q[free], n[free]
            t = q @ np.array([-n[0][1], n[0][0]])
            tiny = 7 * max(0, 4 - (t.max() - t.min()))              # a face of which one sees only a corner here is a poor place
            lone = np.array([np.sort(np.linalg.norm(q - p, axis=1))[min(3, len(q) - 1)] for p in q])     # ends and lone points are poor places
            mid = np.median(q, axis=0)
            far = np.linalg.norm(q - mid, axis=1)
            for j in range(len(q)):
                out.append(dict(kind='edge', uv=q[j], n=n[j], cost=tiny + 1.2 * min(lone[j], 6) + 5 * far[j] / (far.max() + 1e-6) + (20 if far[j] > .85 * far.max() > 1 else 0)))         # not at a corner
        return out

    def _cyl(self, v, m):
        d, c = m['d'], m['o'] + m['d'] * (m['t0'] + m['t1']) / 2
        k = abs(d @ v.N)
        if k > .999:
            uv = self.flat2(v, c[None])[0]
            a = np.radians(np.arange(0, 360, 6))
            ring = uv + m['r'] * np.c_[np.cos(a), np.sin(a)]
            vis = self.see(v)(ring)
            e = np.cross(d, v.N if k < .9 else (v.X if abs(d @ v.X) < .9 else v.Y)); e /= np.linalg.norm(e)
            f = np.cross(d, e)
            t = m['t1'] if d @ v.N > 0 else m['t0']                       # the end that looks at the viewer
            r = m['r'] + (-.06 if m['internal'] else .06)
            clear = [self.open_to(v, m['o'] + d * t + r * (e * math.cos(a) + f * math.sin(a))) for a in np.radians(np.arange(15, 360, 30))]
            if vis.sum() < 8 or sum(clear) < 5:
                return []
            return [dict(kind='circle', uv=uv, r=m['r'], vis=vis, internal=m['internal'], cost=0 if vis.sum() > 40 else 4)]
        if k < .02:
            e = np.cross(v.N, d)
            e = e / np.linalg.norm(e)
            out = []
            ts = np.linspace(m['t0'], m['t1'], max(5, min(40, int((m['t1'] - m['t0']) / .6))))[1:-1]
            for s in (1, -1):
                q = m['o'] + d * ts[:, None] + e * s * (m['r'] + (-.05 if m['internal'] else .05))
                free = np.array([self.kept(v, p) and self.open_to(v, p) for p in q])
                q = self.flat2(v, m['o'] + d * ts[:, None] + e * s * m['r'])
                vis = self.see(v)(q) & free
                n = self.flat2(v, (e * s)[None])[0] * (-1 if m['internal'] else 1)
                out += [dict(kind='edge', uv=p, n=n, cost=(20 if m['internal'] else 4) + 3 * abs(i / max(1, len(q) - 1) - .5)) for i, (p, o) in enumerate(zip(q, vis)) if o]
            return out
        return []

    def _width(self, v, m):
        if abs(m['d'] @ v.N) > .02:
            return []
        u = self.flat2(v, m['d'][None])[0]
        u = u / np.linalg.norm(u)
        t = np.array([-u[1], u[0]])
        c = self.flat2(v, m['p'][None])[0]
        s = []
        for f in m['faces']:
            q = [e['uv'] for e in self._edges(v, [f])]
            if not q:
                return []
            s.append(np.sort(np.array(q) @ t))
        got = [a for a in s[0] if np.abs(s[1] - a).min() < 1.0]
        if not got:
            return []
        out = []
        lo, hi = min(got), max(got)
        for a in np.linspace(lo, hi, 7)[1:-1] if hi - lo > 1 else [(lo + hi) / 2]:
            p = u * (c @ u) + t * a
            out.append(dict(kind='width', uv=p, u=u, w=m['w'], cost=2 + 3 * abs((a - lo) / (hi - lo + 1e-6) - .5)))
        for a, s in ((lo, -1), (hi, 1)):                                  # outside of the view with extension lines, the place depends on the scale
            out.append(dict(kind='width', uv=u * (c @ u) + t * a, u=u, w=m['w'], out=t * s, cost=3))
        return out

    def _face(self, v, m):
        if m['n'] is None:
            c = [q for g in m['faces'] for q in self._round_face(v, g)]
            return self._edges(v, m['faces']) + c + ([] if c else self._dots(v, m))
        k = m['n'] @ v.N
        if abs(k) < .02:
            return self._edges(v, m['faces'])
        return self._dots(v, m) if k > .98 else []

    def _round_face(self, v, f):
        """outline of a cylinder face seen from the side"""
        c = D._cyl(f)
        if not c or c[0] != 'cyl' or abs(c[2] @ v.N) > .02:
            return []
        g = dict(o=c[1], d=c[2], t0=c[3], t1=c[4], r=c[5], internal=c[8])
        return [q for q in self._cyl(v, g)]

    def _dots(self, v, m):
        """place on a face one looks at, for a leader with a dot"""
        out = []
        for f in m['faces']:
            c = [m['c']]
            for k in (.25, .5, .75):
                for l in (.25, .5, .75):
                    try:
                        p = f.position_at(k, l)
                        c.append(np.array([p.X, p.Y, p.Z]))
                    except Exception:
                        pass
            for i, p in enumerate(c):
                if i:
                    from build123d import Vertex
                    if f.distance_to(Vertex(*map(float, p))) > .02:
                        continue
                    n = f.normal_at(tuple(map(float, p)))
                    if np.array([n.X, n.Y, n.Z]) @ v.N < .5:
                        continue
                if self.kept(v, p) and self.open_to(v, p):
                    out.append(dict(kind='dot', uv=self.flat2(v, p[None])[0], cost=12))
        return out


# ============================================================================ put it on paper
class Placer:
    LIMIT = 420.0

    def __init__(self, S, views, places, area, h):
        self.S, self.views, self.P, self.area, self.h = S, views, places, area, h
        self.leads, self.total, self.bad = [], 0.0, []

    # ---- size of a block
    def measure(self, b):
        h = self.h
        w1 = D.text_width(b.text, h) + b.boxed * h if b.text else 0
        rows = [frame_size(r, h) for r in b.rows]
        ball = .6 * h + 2.3 * h * len(b.m) if b.m else 0
        first = w1 if b.text else rows[0][0] + ball if rows else 0        # end of the line where the leader comes in
        w = max([w1 + (0 if rows else ball)] + [r[0] + (0 if i else ball) for i, r in enumerate(rows)] + [D.text_width(b.note, .85 * h) if b.note else 0])
        if not rows:
            first = w
        H = ((2.1 if b.boxed else 1.7) * h if b.text else 0) + sum(r[1] for r in rows) + (1.45 * h if b.note else 0)
        if b.letters:
            H += 4.3 * h
            w = max(w, 2.6 * h * len(b.letters) + 1.2 * h)
        return w, H, first

    def draw_block(self, b, x, y):
        """x, y = upper left corner"""
        S, h = self.S, self.h
        w, H, first = self.measure(b)
        yy = y
        if b.text and b.boxed:
            boxed(S, b.text, x + D.text_width(b.text, h) / 2 + .5 * h, y - h, h)
            yy -= 2.1 * h
        elif b.text:
            S.text(x, y - 1.35 * h, b.text, h, mark=False)
            yy -= 1.7 * h
        for r in b.rows:
            yy -= draw_frame(S, r, x, yy, h)[1]
        if b.m:
            for i, k in enumerate(b.m):
                at = (frame_size(b.rows[0], h)[0], y - (2.7 if b.text else 1) * h + (.15 * h if len(b.rows) > 1 and not b.rows[0].lower else 0)) if b.rows else (D.text_width(b.text, h) + b.boxed * h, self.mid(b, y))
                balloon(S, k, x + at[0] + 1.7 * h + 2.3 * h * i, at[1], h)
        base = yy
        if b.letters:
            wide = frame_size(b.rows[-1], h)[0] if b.rows else D.text_width(b.text or '', h) + b.boxed * h
            if not b.rows:
                S.line([(x, yy), (x + max(wide, 2.6 * h * len(b.letters)), yy)], .1 * h, mark=False, z=5)
            for i, l in enumerate(b.letters):
                cx = x + 1.6 * h + 2.6 * h * i
                triangle(S, (cx, yy), (0, -1), h)
                S.line([(cx, yy - 1.1 * h), (cx, yy - 2.1 * h)], .1 * h, mark=False, z=5)
                datum_box(S, l, cx, yy - 3.1 * h, h)
            base = yy - 4.3 * h
        if b.note:
            S.text(x, base - 1.25 * h, b.note, .85 * h, c='.15', mark=False)
        S.txt[S._cells((x - .5, y - H - .3, x + w + .5, y + .5))] = 1

    def mid(self, b, y):
        return y - (.85 if b.text else 1.0) * self.h

    # ---- cost of a line on paper
    def way(self, pts, skip=1.0):
        S, c, txt = self.S, 0.0, 0
        for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
            a, b = np.asarray(a, float), np.asarray(b, float)
            l = np.linalg.norm(b - a)
            if l < 1e-6:
                continue
            s = np.arange(skip if i == 0 else 0, l, .4)
            if not len(s):
                continue
            q = ((a + (b - a) / l * s[:, None]) / S.G).astype(int)
            q = np.clip(q, 0, [S.occ.shape[1] - 1, S.occ.shape[0] - 1])
            o = S.occ[q[:, 1], q[:, 0]] > 0
            c += 3.0 * (np.diff(np.r_[0, o.astype(int)]) == 1).sum() + 1.0 * o.sum()
            txt += (S.txt[q[:, 1], q[:, 0]] > 0).sum()
            for p, r in self.leads:
                if _cross(a, b, p, r):
                    c += 160
        return c + (400 if txt > 1 else 0)

    def _free(self, w, H, pad=1.3, step=1.5):
        """upper left corners where a box of this size covers nothing, with the price of the place"""
        S, G = self.S, self.S.G
        full = ((S.occ + S.txt) > 0).astype(np.int32)
        I = np.pad(full.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        A = self.area
        x = np.arange(A[0] + pad, A[2] - w - pad, step)
        y = np.arange(A[1] + H + pad, A[3] - pad, step)
        if not len(x) or not len(y):
            return np.zeros((0, 2)), np.zeros(0)
        X, Y = np.meshgrid(x, y)
        X, Y = X.ravel(), Y.ravel()
        i = lambda q, n: np.clip((q / G).astype(int), 0, n)
        a, b = i(X - pad, full.shape[1]), i(Y - H - pad, full.shape[0])
        c, d = i(X + w + pad, full.shape[1] - 1) + 1, i(Y + pad, full.shape[0] - 1) + 1
        ok = I[d, c] - I[b, c] - I[d, a] + I[b, a] == 0
        X, Y = X[ok], Y[ok]
        p = np.zeros(len(X))
        for v in self.views:                                              # not inside the outline of a view, if there is another place
            q = v.paper()
            ox = np.minimum(X + w, q[2]) - np.maximum(X, q[0])
            oy = np.minimum(Y, q[3]) - np.maximum(Y - H, q[1])
            p += np.where((ox > 0) & (oy > 0), 45.0, 0)
        return np.c_[X, Y], p

    def targets(self, feat, want=None):
        out = []
        for v in self.views:
            if want and not same_view(v.name, want):
                continue
            for t in self.P.get(v, feat):
                if t.get('out') is None:
                    out.append((v, t))
                    continue
                a, o, c = v.paper(), t['out'], v.uv(t['uv'])
                if abs(o).max() < .999:
                    continue
                i = int(abs(o[1]) > .5)
                far = a[2 + i] - c[i] if o[i] > 0 else c[i] - a[i]
                for d in (6, 10, 15, 21, 28):
                    out.append((v, {**t, 'uv': t['uv'] + o * (far + d) / v.s, 'ext': far + d, 'cost': 3 + .35 * (far + d)}))
        if any(t['kind'] != 'dot' for _, t in out):
            out = [q for q in out if q[1]['kind'] != 'dot']
        return out

    def block(self, b):
        h = self.h
        w, H, first = self.measure(b)
        pos, price = self._free(w, H)
        tg = self.targets(b.feat, b.view)
        if not tg:
            raise GdtError(f'{b.rows[0].words() if b.rows else "datum " + b.letters[0]} on {b.feat.name}: ' + (f'not visible in view {b.view!r}. ' if b.view else 'not visible in any view. ') + 'Views here: ' + ', '.join(v.name for v in self.views) + '. Add a view or a section where one can see it')
        if not len(pos):
            return 1e9
        if len(tg) > 80:
            tg = sorted(tg, key=lambda q: q[1]['cost'])
            tg = tg[:40] + tg[40::max(1, len(tg) // 30)]
        my = self.mid(b, pos[:, 1])
        near = self._neighbors(pos, w, H)
        C, A, K, I, W = [], [], [], [], []                                # price without crossings, tip, knee, number of the place, (side, view, target, sign)
        for v, t in tg:
            c, more = v.uv(t['uv']), 0.0
            if t.get('ext'):                                              # the extension lines must not cross a text
                e = [c + t['u'] * q * t['w'] * v.s / 2 for q in (1, -1)]
                more = sum(self.way([p, p - t['out'] * (t['ext'] - 1)], 0) for p in e) + self.way(e, 0)      # nor the dimension line itself
            for side in (-1, 1):
                x0 = pos[:, 0] - .6 if side < 0 else pos[:, 0] + first + .6
                knee = np.c_[x0 + side * 2.4, my]
                base = price + near[id(v)] + t['cost'] + more + (6 if side > 0 else 0)
                for s in (1, -1) if t['kind'] == 'width' else (0,):
                    o = c + t['u'] * s * (t['w'] * v.s / 2 + 4.0) if s else c
                    stub = self.way([o - t['u'] * s * 4.0, o], 0) if s else 0          # the short end of a width line must not cross another leader
                    e = knee - o
                    l = np.linalg.norm(e, axis=1)
                    tip = np.repeat(o[None], len(l), 0)
                    if t['kind'] == 'circle':
                        r = t['r'] * v.s
                        a = np.degrees(np.arctan2(e[:, 1], e[:, 0])) % 360
                        ok = (l > r + 2.0) & t['vis'][(np.round(a / 6).astype(int)) % 60]
                        tip, cost = c + e / np.maximum(l, 1e-6)[:, None] * r, l - r
                    elif t['kind'] == 'edge':
                        k = (e @ t['n']) / np.maximum(l, 1e-6)
                        ok, cost = (l > 3.0) & (k > .35), l + 6 * (1 - k)
                    elif t['kind'] == 'dot':
                        ok, cost = l > 3, l
                    else:
                        ok, cost = (l > .8) & ((e @ t['u']) * s / np.maximum(l, 1e-6) > .25), l + 5
                    i = np.array(_low(np.where(ok, cost + base + stub, 1e9), 60), int)
                    if len(i):
                        C.append((cost + base + stub)[i]); A.append(tip[i]); K.append(knee[i]); I.append(i); W += [(side, v, t, s)] * len(i)
        if not C:
            return 1e9
        C, A, K, I = np.concatenate(C), np.vstack(A), np.vstack(K), np.concatenate(I)
        j = np.argsort(C)[:4000]
        C, A, K, I = C[j], A[j], K[j], I[j]
        box = np.c_[pos[I, 0] - .3, pos[I, 1] - H - .3, pos[I, 0] + w + .3, pos[I, 1] + .3]
        tot = C + self._ways(A, K) + np.where(_through(A, K, box), 1e9, 0)
        for u in self.views:                                              # a leader through another view is hard to read
            o = np.repeat(np.array(u.paper(), float)[None], len(A), 0)
            tot += 30 * (np.array([W[q][1] is not u for q in j]) & _through(A, K, o))
        for q, r in ((-1, 1), (-1, -1), (1, 1)):                          # a size must not stand on its own dimension or extension lines
            e = np.zeros((2, len(A), 2))
            for n, k in enumerate(j):
                _, v, t, _ = W[k]
                if t['kind'] == 'width':
                    c = v.uv(t['uv'])
                    e[0, n] = c + t['u'] * q * t['w'] * v.s / 2 + (t['out'] * 1.5 if t.get('ext') and q == r else 0)
                    e[1, n] = c + t['u'] * r * t['w'] * v.s / 2 - (t['out'] * (t['ext'] - 1) if t.get('ext') and q == r else 0)
            tot += np.where(np.abs(e[0] - e[1]).max(axis=1) > 1e-6, 1e9 * _through(e[0], e[1], box), 0)
        if b.around:                                                      # the all-around circle at the knee must not touch a text
            r = np.linspace(-1.1, 1.1, 7) * h
            x, y = [np.clip(((K[:, k, None] + r) / self.S.G).astype(int), 0, self.S.txt.shape[1 - k] - 1) for k in (0, 1)]
            tot += 80 * (self.S.txt[y[:, :, None], x[:, None, :]] > 0).any(axis=(1, 2)) + 25 * (self.S.occ[y[:, :, None], x[:, None, :]] > 0).any(axis=(1, 2))      # nor a line
        i = int(np.argmin(tot))
        if tot[i] >= 1e8:
            return 1e9
        side, v, t, s = W[j[i]]
        self.draw_block(b, *pos[I[i]])
        self._draw_lead(b, self._lead(b, pos[I[i]], side, first, v, t, s), v, t, s)
        return float(tot[i])

    def _ways(self, A, B, skip=1.2):
        """way() for many straight lines at once"""
        S, n = self.S, 100
        d = B - A
        l = np.maximum(np.linalg.norm(d, axis=1), 1e-6)
        f = skip / l[:, None] + (1 - skip / l[:, None]) * np.linspace(0, 1, n)[None]
        q = ((A[:, None] + d[:, None] * f[..., None]) / S.G).astype(int)
        x, y = np.clip(q[..., 0], 0, S.occ.shape[1] - 1), np.clip(q[..., 1], 0, S.occ.shape[0] - 1)
        o, t = S.occ[y, x] > 0, S.txt[y, x] > 0
        c = 3.0 * ((o[:, 1:] & ~o[:, :-1]).sum(1) + o[:, 0]) + o.mean(1) * l / .4 + 400.0 * (t.mean(1) * l / .4 > 1)
        for p, r in self.leads:
            s = lambda u, v, w: (v[..., 0] - u[..., 0]) * (w[..., 1] - u[..., 1]) - (v[..., 1] - u[..., 1]) * (w[..., 0] - u[..., 0])
            p, r = np.asarray(p, float)[None], np.asarray(r, float)[None]
            c += 160.0 * ((s(A, B, p) * s(A, B, r) < -1e-9) & (s(p, r, A) * s(p, r, B) < -1e-9))
        return c

    def _neighbors(self, P, w, H):
        """a block next to another view looks as if it belonged there: price per place and view"""
        q = np.c_[P[:, 0] + w / 2, P[:, 1] - H / 2]
        d = {}
        for v in self.views:
            o = np.array(v.paper())
            d[id(v)] = np.linalg.norm(np.maximum(np.maximum(o[:2] - q, q - o[2:]), 0), axis=1)
        return {i: 8.0 * np.any([o < m - 4 for k, o in d.items() if k != i] or [np.zeros(len(q), bool)], axis=0) for i, m in d.items()}

    def _lead(self, b, p, side, first, v, t, s):
        h = self.h
        x0 = p[0] - .6 if side < 0 else p[0] + first + .6
        y = self.mid(b, p[1])
        end, knee = np.array([x0, y]), np.array([x0 + side * 2.4, y])
        c = v.uv(t['uv'])
        if t['kind'] == 'circle':
            u = (knee - c) / np.linalg.norm(knee - c)
            return [c + u * t['r'] * v.s, knee, end]
        if t['kind'] == 'width':
            return [c + t['u'] * s * t['w'] * v.s / 2, c + t['u'] * s * (t['w'] * v.s / 2 + 4.0), knee, end]
        return [c, knee, end]

    def _draw_lead(self, b, pts, v, t, s):
        S = self.S
        lw = .18
        S.line(pts, lw, z=5)
        self.leads += list(zip(pts[:-1], pts[1:]))
        a, q = np.asarray(pts[0]), np.asarray(pts[1])
        u = (a - q) / np.linalg.norm(a - q)
        if t['kind'] == 'dot':
            S.fill(_arc(a[0], a[1], .6, n=16))
        elif t['kind'] == 'width':
            o = v.uv(t['uv']) * 2 - a
            if t.get('ext'):
                for e in (a, o):
                    S.line([e - t['out'] * (t['ext'] - 1), e + t['out'] * 1.5], .13, '.2', z=4)
            wide = t['w'] * v.s > 9
            S.line([a, o] if wide else [a, o + (o - a) / np.linalg.norm(o - a) * 4], lw, z=5)
            S.arrow(a, -u if wide else u, 2.2); S.arrow(o, u if wide else -u, 2.2)
        else:
            S.arrow(a, u, 2.4)
        if b.around:
            S.line(_arc(*pts[-2], .75 * self.h), .18, z=5)

    # ---- datum on a flat face
    def flag(self, l, feat, q):
        h, S = self.h, self.S
        tg = self.targets(feat, q.get('view'))
        if not tg:
            raise GdtError(f'datum {l} on {feat.name}: ' + (f'not visible in view {q["view"]!r}. ' if q.get('view') else 'not visible in any view. ') + 'Views here: ' + ', '.join(v.name for v in self.views) + '. Add a view or a section')
        ms = listed(q.get('m'))
        full = ((S.occ + S.txt) > 0)
        best = None
        cand = []
        for v, t in tg:
            c = v.uv(t['uv'])
            if t['kind'] == 'edge':
                cand.append((v, t, c, t['n'], 0.0, None))
                e = np.array([-t['n'][1], t['n'][0]])                     # on an extension line outside the view
                for s in (1, -1):
                    d = e * s
                    o = v.paper()
                    if abs(d).max() < .999:
                        continue
                    i = int(abs(d[1]) > .5)
                    out = (o[2 + i] - c[i]) if d[i] > 0 else (c[i] - o[i])
                    cand.append((v, t, c + d * (out + 5), t['n'], 7 + .4 * out, c + d * 1))
            elif t['kind'] == 'dot':
                for a in range(0, 360, 30):
                    cand.append((v, t, c, np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]), 6.0, None))
        for v, t, tip, n, extra, ext in cand:
            for L in (5, 7, 10, 14, 19, 26, 34, 44):
                m = tip + n * (L + h)
                wide = h + (2.5 * h * len(ms))
                bx = (m[0] - h - .8, m[1] - h - .8, m[0] + wide + .8, m[1] + h + .8)
                if n[0] < -.3:                                            # the line leaves to the right: the numbers stand left of the letter
                    bx = (m[0] - wide - .8, bx[1], m[0] + h + .8, bx[3])
                if bx[0] < self.area[0] or bx[1] < self.area[1] or bx[2] > self.area[2] or bx[3] > self.area[3]:
                    continue
                k = extra + L + t['cost']
                if best and k >= best[0]:
                    continue
                c = full[S._cells(bx)].sum()
                k += 40 * min(c, 12)
                for o in self.views:
                    p = o.paper()
                    if min(bx[2], p[2]) > max(bx[0], p[0]) and min(bx[3], p[3]) > max(bx[1], p[1]):
                        k += 30
                k += self.way([tip, m - n * h], 1.0)
                if ext is not None:
                    k += .7 * self.way([ext, tip], 1.5)
                if best is None or k < best[0]:
                    best = (k, v, t, tip, n, L, m, ext, ms)
        if best is None:
            return 1e9
        k, v, t, tip, n, L, m, ext, ms = best
        if ext is not None:
            S.line([ext, tip + (tip - ext) / np.linalg.norm(tip - ext) * 2.0], .13, z=4)
        if t['kind'] == 'dot':
            S.fill(_arc(tip[0], tip[1], .6, n=16))
        else:
            triangle(S, tip, n, h)
        a, b = tip + n * (0 if t['kind'] == 'dot' else 1.1 * h), m - n * h * min(1 / max(abs(n)), 1.42)
        S.line([a, b], .1 * h, z=5)
        self.leads.append((a, b))
        datum_box(S, l, *m, h)
        for i, q in enumerate(ms):
            balloon(S, q, m[0] + (-1 if n[0] < -.3 else 1) * (2.45 * h + 2.3 * h * i), m[1], h)
        e = 2.5 * h * len(ms)
        S.txt[S._cells((m[0] - h - .5 - (e if n[0] < -.3 else 0), m[1] - h - .5, m[0] + h + .5 + (0 if n[0] < -.3 else e), m[1] + h + .5))] = 1
        tr = np.array([tip - h * .8, tip + h * .8])
        S.txt[S._cells((*(tr[0] + n * .5), *(tr[1] + n * .5)))] = 1
        return k

    # ---- boxed basic sizes
    def basic(self, q):
        S, h = self.S, self.h
        s = D.fmt(q['value'])
        ms = listed(q.get('m'))
        tw = D.text_width(s, h) + 1.0 * h
        best = None
        for v in self.views:
            if q['view'] and not same_view(v.name, q['view']):
                continue
            if abs(q['v'] @ v.N) > .02:
                continue
            u = self.P.flat2(v, q['v'][None])[0]
            ends = []
            for f in (q['a'], q['b']):
                e = []
                for i, m in enumerate(f.members[:1]):
                    if f.kind == 'cyl':
                        c = f.point(i)
                        if abs(m['d'] @ v.N) > .999:
                            t = self.P.get(v, Feature('cyl', [m], ''))
                            e += [(self.P.flat2(v, c[None])[0], 0 if t else 25, 'center')]
                        elif abs(m['d'] @ v.N) < .02:
                            for k in ('t0', 't1'):
                                e.append((self.P.flat2(v, (m['o'] + m['d'] * m[k])[None])[0], 9, 'axis'))
                    elif f.kind == 'width':
                        e += [(self.P.flat2(v, m['p'][None])[0], 3, 'center')]
                    else:
                        t = [k for k in self.P.get(v, f) if k['kind'] == 'edge']
                        t = sorted(t, key=lambda k: k['cost'])[::max(1, len(t) // 6)]
                        e += [(k['uv'], .3 * k['cost'], 'edge') for k in t]
                ends.append(e)
            if not ends[0] or not ends[1]:
                continue
            if abs(u).max() > .9999:                                      # level or upright dimension
                i = int(abs(u[1]) > .5)                                   # 0 = level
                o = v.paper()
                for ea, pa, ka in ends[0]:
                    for eb, pb, kb in ends[1]:
                        A, B = v.uv(ea), v.uv(eb)
                        a, b = sorted((A[i], B[i]))
                        L = b - a
                        short = L < (tw if i == 0 else 2 * h) + 6
                        for y in [o[1 - i] - k for k in np.arange(7, 60, 3)] + [o[3 - i] + k for k in np.arange(7, 60, 3)] + list(np.arange(o[1 - i] + 2, o[3 - i] - 2, 4)):
                            in_view = o[1 - i] < y < o[3 - i]
                            if in_view and q.get('outside'):
                                continue
                            if short:
                                bx = (b + 6.2, y - h, b + 6.2 + tw, y + h) if i == 0 else (y - tw / 2, b + 6.2, y + tw / 2, b + 6.2 + 2 * h)
                            else:
                                m = (a + b) / 2
                                bx = (m - tw / 2, y - h, m + tw / 2, y + h) if i == 0 else (y - tw / 2, m - h, y + tw / 2, m + h)
                            x = (bx[0] - .6, bx[1] - .6, bx[2] + .6 + 2.3 * h * len(ms), bx[3] + .6)
                            R = self.area
                            if x[0] < R[0] or x[1] < R[1] or x[2] > R[2] or x[3] > R[3]:
                                continue
                            c = pa + pb + .5 * (abs(A[1 - i] - y) + abs(B[1 - i] - y)) + (14 if in_view else 0)
                            if best and c >= best[0]:
                                continue
                            f = (lambda p, r: np.array([p, r])) if i == 0 else (lambda p, r: np.array([r, p]))
                            c += 60 * min(8, int(((S.occ + S.txt)[S._cells(x)] > 0).sum())) + self.way([f(a - (5 if short else 0), y), f(b + (6 if short else 0), y)], 0) + .5 * self.way([A, f(A[i], y)], 1.5) + .5 * self.way([B, f(B[i], y)], 1.5)
                            if best is None or c < best[0]:
                                best = (c, v, 'line', (A, B, a, b, y, i, short, bx, ka, kb))
            else:                                                         # slanted: line from middle to middle
                A, B = v.uv(ends[0][0][0]), v.uv(ends[1][0][0])
                n0 = np.array([-u[1], u[0]])
                for off, k, sd in [(0, k, sd) for k in (.5, .35, .65) for sd in (1, -1)] + [(o * sd, k, sd) for o in range(7, 61, 3) for k in (.5, 1.25, -.25) for sd in (1, -1)]:
                        n, a, b = n0 * sd, A + n0 * off, B + n0 * off
                        if abs(off) and k in (1.25, -.25):                # text behind the end of the line
                            m = (b if k > 1 else a) + (B - A) / np.linalg.norm(B - A) * (max(tw, 2 * h) / 2 + 6) * (1 if k > 1 else -1)
                        else:
                            m = a + (b - a) * k + n * (max(tw, 2 * h) / 2 + 2)
                        x = (m[0] - tw / 2 - .4, m[1] - h - .4, m[0] + tw / 2 + .4 + 2.3 * h * len(ms), m[1] + h + .4)
                        if x[0] < self.area[0] or x[1] < self.area[1] or x[2] > self.area[2] or x[3] > self.area[3]:
                            continue
                        c = 10 + ends[0][0][1] + ends[1][0][1] + abs(off) + 60 * min(8, int(((S.occ + S.txt)[S._cells(x)] > 0).sum())) + self.way([a, b], 1)
                        if off:
                            c += .5 * self.way([A, a], 1.5) + .5 * self.way([B, b], 1.5) + (8 if k != .5 else 0)
                        if best is None or c < best[0]:
                            best = (c, v, 'slant', (A, B, m, off, k))
        if best is None:
            raise GdtError(f'basic size {s} between {q["a"].name} and {q["b"].name}: no view shows it' + (f' (view={q["view"]!r})' if q['view'] else '') + '. Views here: ' + ', '.join(v.name for v in self.views))
        c, v, k, p = best
        if k == 'line':
            A, B, a, b, y, i, short, bx, ka, kb = p
            f = (lambda q, r: np.array([q, r])) if i == 0 else (lambda q, r: np.array([r, q]))
            for E in (A, B):
                g = math.copysign(1, y - E[1 - i])
                if abs(y - E[1 - i]) > 1.5:
                    S.line([f(E[i], E[1 - i] + g), f(E[i], y + 1.5 * g)], .13, '.2', z=4)
            if short:
                S.line([f(a - 5, y), f(b + 6.2, y)], .13, z=4)
                S.arrow(f(a, y), f(1, 0)); S.arrow(f(b, y), f(-1, 0))
            else:
                r = (tw / 2 if i == 0 else h) + .3
                S.line([f(a, y), f((a + b) / 2 - r, y)], .13, z=4); S.line([f(min((a + b) / 2 + r + (2.3 * h * len(ms) if i == 0 else 0), b - 2.5), y), f(b, y)], .13, z=4)
                S.arrow(f(a, y), f(-1, 0)); S.arrow(f(b, y), f(1, 0))
            self.leads.append((f(a, y), f(b, y)))
        else:
            A, B, m, off, k = p
            u = (B - A) / np.linalg.norm(B - A)
            n = np.array([-u[1], u[0]]) * off
            if off:
                e = n / np.linalg.norm(n)
                for E in (A, B):
                    S.line([E + e, E + n + 1.5 * e], .13, '.2', z=4)
                A, B = A + n, B + n
                if k > 1 or k < 0:                                        # the text stands behind the end, a line leads to it
                    E = B if k > 1 else A
                    d = m - E
                    r = min((tw / 2) / max(abs(d[0]), 1e-6), h / max(abs(d[1]), 1e-6))
                    S.line([E, E + d * max(0, 1 - r)], .13, z=4)
            S.line([A, B], .13, z=4); S.arrow(A, -u); S.arrow(B, u)
            bx = (m[0] - tw / 2, m[1] - h, m[0] + tw / 2, m[1] + h)
            self.leads.append((A, B))
        boxed(S, s, (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2, h)
        for i, k in enumerate(ms):
            balloon(S, k, bx[2] + 1.4 * h + 2.3 * h * i, (bx[1] + bx[3]) / 2, h)
        S.txt[S._cells((bx[0] - .3, bx[1] - .3, bx[2] + 2.3 * h * len(ms) + .3, bx[3] + .3))] = 1
        return c


def boxed(S, s, cx, cy, h):
    """basic size: number in a box"""
    w = D.text_width(s, h) + 1.0 * h
    S.line([(cx - w / 2, cy - h), (cx + w / 2, cy - h), (cx + w / 2, cy + h), (cx - w / 2, cy + h), (cx - w / 2, cy - h)], .08 * h, mark=False, z=5)
    S.text(cx, cy, s, h, 'center', 'center', mark=False)
    return w


def _low(c, k):
    i = np.argpartition(c, min(k, len(c) - 1))[:k] if len(c) > k else np.arange(len(c))
    return [j for j in i if c[j] < 1e8]


def _cross(a, b, p, q):
    s = lambda u, v, w: (v[0] - u[0]) * (w[1] - u[1]) - (v[1] - u[1]) * (w[0] - u[0])
    return s(a, b, p) * s(a, b, q) < -1e-9 and s(p, q, a) * s(p, q, b) < -1e-9


def _through(A, B, box):
    """which of the lines A B go through their box?"""
    t0, t1 = np.zeros(len(A)), np.ones(len(A))
    d = np.where(abs(B - A) < 1e-9, 1e-9, B - A)
    for i in (0, 1):
        p, q = (box[:, i] - A[:, i]) / d[:, i], (box[:, i + 2] - A[:, i]) / d[:, i]
        t0, t1 = np.maximum(t0, np.minimum(p, q)), np.minimum(t1, np.maximum(p, q))
    return t0 < t1


def same_view(name, want):
    n = lambda t: re.sub(r'\s+', '', str(t[0] if isinstance(t, (tuple, list)) else t).lower()).lstrip('+')
    return n(name) == n(want)


def place(S, scheme, views, inside, area, h, places=None):
    """draws all symbols of a scheme on a sheet that holds the views already. Tries some orders and keeps the best. Returns the cost, 1e9 = no room"""
    P = places or Places(views, inside)
    P.views = views
    keep = [list(getattr(S, k)) for k in ('lines', 'texts', 'fills')], S.occ.copy(), S.txt.copy()

    def reset():
        for k, v in zip(('lines', 'texts', 'fills'), keep[0]):
            getattr(S, k)[:] = v
        S.occ[:], S.txt[:] = keep[1], keep[2]
    jobs = [('flag', q) for q in scheme.flags] + [('basic', q) for q in scheme.basic]
    blocks = [('block', b) for b in scheme.blocks]
    rng = np.random.default_rng(7)
    best = None
    size = lambda b: -np.prod(Placer(S, views, P, area, h).measure(b)[:2])
    few = lambda b: len(Placer(S, views, P, area, h).targets(b.feat, b.view))
    tries = [jobs + sorted(blocks, key=lambda j: size(j[1])), jobs + sorted(blocks, key=lambda j: few(j[1])), sorted(blocks, key=lambda j: size(j[1])) + jobs, jobs + blocks]
    for i in range(8):
        q = list(blocks)
        rng.shuffle(q)
        tries.append((jobs if i % 2 else []) + [tuple(k) for k in q] + ([] if i % 2 else jobs))

    def run(order):
        pl = Placer(S, views, P, area, h)
        tot, worst = 0.0, 0.0
        run.why = ''
        for k, q in order:
            c = pl.flag(*q) if k == 'flag' else pl.basic(q) if k == 'basic' else pl.block(q)
            tot += c; worst = max(worst, c)
            if c > pl.LIMIT:
                w = q[2].get('view') if k == 'flag' else q.view if k == 'block' else q['view']
                run.why = (f'datum {q[0]}' if k == 'flag' else (q.rows[0].words() if q.rows else 'datum ' + q.letters[0]) + ' on ' + q.feat.name if k == 'block' else f'basic size {D.fmt(q["value"])}') + (f' (view={w!r})' if w else '')
                place.why = run.why
            if best and tot >= best[0] or c > pl.LIMIT * 3:
                return tot + (1e9 if c > pl.LIMIT * 3 else 0), worst
        return tot, worst
    for o in tries:
        reset()
        c, w = run(o)
        if best is None or c < best[0]:
            best = (c, w, o)
    reset()
    order, limit = best[2], best[0]
    best = None
    if limit >= 1e9:
        return 1e9
    c, w = run(order)
    return c if w < Placer.LIMIT else 1e9


place.why = ''


# ============================================================================ page with the table of what to measure
def draw_general(S, scheme, x, y, w, h):
    """general tolerance: words, frame with the all over sign. y = top. Returns the y below it"""
    row, text, ms = scheme.general
    if row is None:
        for q in D.wrap(text, h * .9, w):
            y -= 1.6 * h
            S.text(x, y, q, .9 * h)
        return y - .6 * h
    S.text(x, y - 1.3 * h, 'UNLESS OTHERWISE SPECIFIED, ALL OVER', .8 * h, bold=True)
    y -= 2.1 * h
    S.line(_arc(x + 1.1 * h, y - h, .5 * h), .18); S.line(_arc(x + 1.1 * h, y - h, .9 * h), .18)
    S.line([(x + 1.1 * h, y - h), (x + 3.2 * h, y - h)], .18)
    fw, fh = draw_frame(S, row, x + 3.2 * h, y, h)
    for i, k in enumerate(ms):
        balloon(S, k, x + 3.2 * h + fw + 1.6 * h + 2.3 * h * i, y - h, h)
    y -= fh + .3 * h
    if text:
        for q in D.wrap(text, h * .85, w):
            y -= 1.5 * h
            S.text(x, y, q, .85 * h)
    return y - .5 * h


def table(S, x, y, widths, rows, h, ymin, head=None):
    """rows of cells with wrapped words. Returns (y, rows that did not fit)"""
    W = sum(widths)
    lh = 1.55 * h

    def one(r, bold=False):
        nonlocal y
        c = [D.wrap(str(t), h, q - 3) if not callable(t) else [''] for t, q in zip(r, widths)]
        H = max(len(q) for q in c) * lh + .9 * h
        H = max(H, 2.6 * h) if any(callable(t) for t in r) else H
        if y - H < ymin:
            return False
        p = x
        for t, q, k in zip(r, widths, c):
            if callable(t):
                t(p + q / 2, y - H / 2)
            else:
                for i, l in enumerate(k):
                    S.text(p + 1.5, y - .45 * h - lh * (i + 1) + .35 * h, l, h, bold=bold)
            p += q
        S.line([(x, y - H), (x + W, y - H)], .3 if bold else .13)
        y -= H
        return True
    top = y
    S.line([(x, y), (x + W, y)], .3)
    left = list(rows)
    if head:
        if not one(head, True):
            return y, left
    done = 0
    while left and one(left[0]):
        left.pop(0); done += 1
    if not done:                                                          # only the head fits: do not leave it alone
        return None, rows
    p = x
    for q in [0] + list(widths):
        p += q
        S.line([(p, top), (p, y)], .13)
    return y, left


def pages(dr, scheme, size='A4', first=2):
    """sheets with datums, the table of what to measure, and the meaning of the symbols"""
    h = 2.5 if size == 'A4' else 3.5
    out, new = [], None

    def sheet():
        S = D.Sheet(size)
        W, H = S.w, S.h
        S.line([(10, 10), (W - 10, 10), (W - 10, H - 10), (10, H - 10), (10, 10)], .7)
        S.line([(10, 19), (W - 10, 19)], .35)
        S.text(12, 12.6, dr.part, 4, bold=True)
        x = 12 + D.text_width(dr.part, 4) * 1.12 + 8
        S.text(x, 14.6, D.us(dr.material()), 2.3)
        S.text(x, 11.3, f"Rev {dr.opt.get('rev', 'A')}   {STANDARD}   units mm   {time.strftime('%Y-%m-%d')}", 2.3)
        S.text(W - 12, 14.6, dr.STATUS, 2.3, 'right', bold=True)
        S.text(W - 12, 11.3, f'{D.CREDIT}   sheet 1 of 1', 2.0, 'right')
        S.text(12, H - 16.5, 'HOW TO CHECK THIS PART', 3.5, bold=True)
        out.append(S)
        return S, H - 21
    S, y = sheet()
    W = S.w - 24
    if scheme.datums:
        S.text(12, y - 1.6 * h, 'Datums: hold or measure the part from these, in the order of the letters', h, bold=True)
        rows = []
        for l, f, q in scheme.datums:
            what = q.get('what') or f.name
            rows.append([lambda cx, cy, l=l: datum_box(out[-1], l, cx, cy, h), what, q.get('how', '')])
        left = rows
        y -= 2.4 * h
        while left:
            yy, left = table(S, 12, y, [4.4 * h, .42 * W, .58 * W - 4.4 * h], left, h, 22, ['', 'Datum is', 'How to hold it'])
            if left:
                S, y = sheet()
            else:
                y = yy
        y -= 1.6 * h
    left = [[lambda cx, cy, k=i + 1: balloon(out[-1], k, cx, cy, h), *m] for i, m in enumerate(scheme.measure)]
    if left:
        c0 = 4.4 * h
        w = [c0] + [(W - c0) * k for k in (.27, .27, .18, .28)]
        while left:
            if y - 9 * h > 22:
                S.text(12, y - 1.6 * h, 'What to measure. The numbers in circles are the same as on the drawing' + ('. A number that is not there: extra check' if len(scheme.numbers) < len(scheme.measure) else ''), h, bold=True)
                yy, left = table(S, 12, y - 2.4 * h, w, left, h, 22, ['', 'What to measure', 'With what', 'Limit', 'If it does not fit'])
                y = yy if yy is not None else y
            if left:
                S, y = sheet()
        y -= 1.6 * h
    chars = []
    for r in scheme.rows + ([scheme.general[0]] if scheme.general and scheme.general[0] else []):
        if r.char not in chars:
            chars.append(r.char)
    rows = [[lambda cx, cy, c=c: symbol(out[-1], c, cx, cy, h), TITLES[c][0].upper() + TITLES[c][1:], CHARS[c][1][0].upper() + CHARS[c][1][1:] + '.'] for c in chars]
    all_rows = scheme.rows + [l for r in scheme.rows for l in r.lower]
    has = {t for r in all_rows for k, t in r.mods if k == 'c'}
    refm = {t for r in all_rows for c in r.refs for k, t in c if k == 'c'}
    circ = lambda t: lambda cx, cy: cell(out[-1], [('c', t)], cx - h, cy, 2 * h, h)
    if 'M' in has | refm:
        rows.append([circ('M'), 'Maximum material condition', 'The number is for the tightest hole or the thickest pin inside its limits. A larger hole or a thinner pin may be off by that much more.'])
    if 'L' in has | refm:
        rows.append([circ('L'), 'Least material condition', 'The number is for the largest hole or the thinnest pin. A tighter one may be off by that much more.'])
    if 'P' in has:
        rows.append([circ('P'), 'Projected zone', 'The zone lies above the face, as high as the number behind the P: there the screw or pin must stand right.'])
    if 'U' in has:
        rows.append([circ('U'), 'Unequal profile', 'The number behind the U is the part of the zone outside of the exact shape. The rest of the zone lies inside.'])
    if 'F' in has:
        rows.append([circ('F'), 'Free state', 'Measure the part lying free, not pressed flat.'])
    if 'T' in has:
        rows.append([circ('T'), 'Tangent plane', 'A flat plate that touches the high points must be inside the zone.'])
    if chars:
        if y - (3 + 3.2 * len(rows)) * h < 22 and len(out) and y < S.h - 60:
            S, y = sheet()
        while rows:
            S.text(12, y - 1.6 * h, 'What the symbols say', h, bold=True)
            y, rows = table(S, 12, y - 2.4 * h, [4.4 * h, 24 * h, W - 28.4 * h], rows, h, 22)
            if rows:
                S, y = sheet()
    return out


# ============================================================================ inspection sheet of a printed part
def view_spec(t):
    """'+y', '-x up y', 'x=0', 'z=12.5 from -z up x' -> (name, axis, sign to the viewer, cut position or None, up vector, title)"""
    title = None
    if isinstance(t, (tuple, list)):
        t, title = t
    s = str(t).strip().lower()
    m = re.fullmatch(r'(?:([+-])([xyz])|([xyz])\s*=\s*(-?\d+(?:\.\d+)?)(?:\s*from\s*([+-])([xyz]))?)(?:\s*up\s*([+-]?)([xyz]))?', s)
    if not m or (m[6] and m[6] != m[3]):
        raise GdtError(f"views: {t!r} is not understood. Write '+y' (seen from +y), 'x=0' (cut at x = 0, seen from +x), 'x=0 from -x', and if needed ' up y' behind it")
    ax = 'xyz'.index(m[2] or m[3])
    sg = -1 if (m[1] or m[5] or '+') == '-' else 1
    up = np.zeros(3)
    if m[8]:
        if 'xyz'.index(m[8]) == ax:
            raise GdtError(f'views: {t!r}: up must be another axis')
        up['xyz'.index(m[8])] = -1 if m[7] == '-' else 1
    else:
        up[2 if ax != 2 else 1] = 1
    cut = float(m[4]) if m[4] is not None else None
    if title is None:
        title = f'SEEN FROM {"+" if sg > 0 else "-"}{"XYZ"[ax]}' if cut is None else f'CUT AT {"XYZ"[ax]} = {D.fmt(cut)}, SEEN FROM {"+" if sg > 0 else "-"}{"XYZ"[ax]}'
    return re.sub(r'\s+', ' ', s), ax, sg, cut, up, title


class Raw:
    """the part in the axes of its script, with the few things that View and the finder need"""

    def __init__(self, shape):
        self.shape = shape
        b = shape.bounding_box()
        self.lo, self.hi = np.array([b.min.X, b.min.Y, b.min.Z]), np.array([b.max.X, b.max.Y, b.max.Z])
        self.size, self.inside, self.warn = self.hi - self.lo, D.solid_test(shape), []


def print_up(A, part):
    """direction that points up on the printer: table, words of the script, list of the last print run"""
    d = A.T.PARTS[part]
    u = d.get('up')
    if u is None:
        import csv
        import printing
        try:
            v = printing.up_from_words(printing.words(A, part), A.mesh(part)[0])
        except Exception:
            v = None
        if v is not None:
            return np.asarray(v, float)
        f = os.path.join(A.dir, 'print', 'parts.csv')
        if os.path.exists(f):
            u = next((r['up'] for r in csv.DictReader(open(f, encoding='utf-8-sig')) if r['part'] == part), None)
    if u is None:
        return None
    if not isinstance(u, str):
        return np.asarray(u, float) / np.linalg.norm(u)
    m = re.fullmatch(r'\s*([+-]?)\s*([xyz])\s*', u.lower())
    return np.eye(3)['xyz'.index(m[2])] * (-1 if m[1] == '-' else 1) if m else None


SCALES = (10, 5, 4, 3, 2, 1.5, 1, 1 / 1.5, .5, .4, 1 / 3, .25, .2, .1)


class Inspect:
    """inspection sheet: two or three views with datums and callouts, then a page with the table"""
    STATUS = 'DESIGNED, NOT BUILT'

    def __init__(self, A, part, opt, qty):
        self.A, self.part, self.opt, self.qty = A, part, opt, qty
        self.M = Raw(A.shape(part))
        self.F = Finder(self.M.shape)
        self.sch = Scheme(opt['gdt'], self.F, printed=True)
        self.warn = self.M.warn + self.sch.warn
        self.up = print_up(A, part)
        if self.up is None:
            self.warn.append("GDT the print direction is not known, add up='z' to PARTS")
        self.layer = opt.get('layer', LAYER)
        self.R = 84
        self.cache = {}
        self.P = Places([], self.M.inside)

    def material(self):
        d = self.A.T.PARTS[self.part]
        return self.opt.get('material') or {'petcf': 'PET-CF, printed', 'tpu': 'TPU 95A, printed', 'peba': 'PEBA 90A, printed'}.get(d.get('mat')) or D.MATERIAL.get(d.get('mat'), d.get('mat', '?'))

    def view(self, t):
        name, ax, sg, cut, up, title = view_spec(t)
        if name not in self.cache:
            N = np.zeros(3); N[ax] = sg
            sh = self.M.shape
            if cut is not None:
                if not self.M.lo[ax] < cut < self.M.hi[ax]:
                    raise GdtError(f'views: {t!r} is outside of the part, {"xyz"[ax]} goes from {D.fmt(self.M.lo[ax])} to {D.fmt(self.M.hi[ax])}')
                sh = D.half(self.M.shape, ax, cut, sg > 0)
            v = D.View(self.M, name, sh, (tuple(N), tuple(np.cross(up, N))))
            v.cut, v.title, v.ax, v.solid = cut, title, ax, sh if cut is not None else None
            if cut is not None:
                to = np.array([v.X, v.Y]).T
                w = lambda q: np.array([[p.X, p.Y, p.Z] for e in D._ordered(q) for p in e]) @ to
                v.polys = [(w(f.outer_wire()), [w(q) for q in f.inner_wires()]) for f in D.cut_faces(self.M.shape, ax, cut)]
            self.cache[name] = v
        return self.cache[name]

    def choose(self):
        """views that show every callout, when the entry names none"""
        need = [(b.feat, b.view) for b in self.sch.blocks] + [(f, q.get('view')) for _, f, q in self.sch.flags]
        cand = ['+y', '+x', '-x', '-y', '+z', '-z']
        for f, _ in need:
            for m in f.members[:1]:
                if f.kind == 'cyl':
                    a = int(np.argmax(abs(m['d'])))
                    for j in range(3):
                        if j != a:
                            cand.append(f'{"xyz"[j]}={D.fmt(m["o"][j])}')
        cand += [w for _, w in need if w]
        good = {}
        for t in dict.fromkeys(cand):
            try:
                v = self.view(t)
                n = {i for i, (f, w) in enumerate(need) if (not w or same_view(v.name, w)) and self.P.get(v, f)}
            except Exception:
                continue
            good[t] = n
            if '=' not in t and len(good) >= 6 and any(all(i in a | b for i in range(len(need))) for a in good.values() for b in good.values()):
                break
        out, have = [], set()
        while len(out) < 4:
            t = max((t for t in good if t not in out), key=lambda t: len(good[t] - have) * 10 + len(good[t]) - (3 if '=' in t else 0), default=None)
            if t is None or (not good[t] - have and len(out) >= 2):
                break
            out.append(t); have |= good[t]
        return out

    # ---- one sheet with some views
    def compose(self, vs, blocks, flags, basics):
        """best scale and places for these views. Returns the sheet or None"""
        W, H = D.SHEETS['A4']
        area = (12, 12, W - 10 - self.R - 2, H - 12)
        aw, ah = area[2] - area[0], area[3] - area[1]
        part = copy.copy(self.sch)
        part.blocks, part.flags, part.basic = blocks, flags, basics
        n = len(vs)
        plans = {1: [[[0]]], 2: [[[0, 1]], [[0], [1]]], 3: [[[0, 1, 2]], [[0, 1], [2]], [[0], [1, 2]], [[0], [1], [2]]], 4: [[[0, 1], [2, 3]], [[0, 1, 2], [3]], [[0, 1, 2, 3]]]}[n]
        for s in SCALES:
            if s > 1 and max(v.wh.max() for v in vs) * s > 95:
                continue
            best = None
            for pl in plans:
                hs = [max(vs[i].wh[1] for i in r) * s for r in pl]
                ws = [sum(vs[i].wh[0] for i in r) * s for r in pl]
                gx, gy = [(aw - w) / (len(r) + 1) for w, r in zip(ws, pl)], (ah - sum(hs) - 6 * len(pl)) / (len(pl) + 1)
                if min(gx) < 13 or gy < 13:
                    continue
                S = D.Sheet('A4')
                y = area[3] - gy
                for r, hh, g in zip(pl, hs, gx):
                    x = area[0] + g
                    y -= hh
                    for i in r:
                        v = vs[i]
                        v.place(x, y + (hh - v.wh[1] * s) / 2, s)
                        x += v.wh[0] * s + g
                    y -= gy + 6
                self.draw_views(S, vs)
                if not self.print_arrow(S, vs, area):
                    continue
                c = place(S, part, vs, self.M.inside, area, 2.5, self.P)
                if c < 1e9 and (best is None or c < best[0]):
                    best = (c, S)
            if best:
                self.s = s
                return best[1], best[0]
        return None

    def draw_views(self, S, vs):
        import shapely.geometry as G
        for v in vs:
            v.draw(S, False)
            if v.cut is not None:
                D.hatch(S, v, [G.Polygon(v.uv(o), [v.uv(k) for k in inn]).buffer(0) for o, inn in v.polys], 1.8)
            for g in self.F.cyls:                                         # axis crosses
                if g['ang'] > 5 and g['internal']:
                    c = v.at(g['o'] + g['d'] * (g['t0'] + g['t1']) / 2)
                    if abs(g['d'] @ v.N) > .999 and self.P.get(v, Feature('cyl', [g], '')):
                        e = min(g['r'] * v.s + 1.5, g['r'] * v.s * 1.5 + .5)
                        for d in ((e, 0), (0, e)):
                            S.line([c - d, c + np.array(d)], .13, '.2', (3, .6, .6, .6) if e > 4 else None)
            a = v.paper()
            S.text((a[0] + a[2]) / 2, a[1] - 5.5, v.title, 2.2, 'center', c='.25', bold=v.cut is not None)

    def print_arrow(self, S, vs, area):
        """arrow with the word UP beside a view where the print direction lies in the paper"""
        if self.up is None:
            return True
        best = None
        for i, v in enumerate(vs):
            u = np.array([self.up @ v.X, self.up @ v.Y])
            if np.linalg.norm(u) < .99:
                continue
            a = v.paper()
            words = [f'layers {D.fmt(self.layer)}', 'on the printer']
            tw = max(D.text_width(w, 2.0) for w in words)
            L = 13
            w, hh = (L + 9, 11.0) if abs(u[0]) > .5 else (tw + 7, L + 6.5)
            w = max(w, tw + 2)
            for x in np.arange(area[0] + 1, area[2] - w, 2):
                for y in np.arange(area[1] + 1, area[3] - hh, 2):
                    b = (x, y, x + w, y + hh)
                    q = S._cells((x - 1, y - 1, x + w + 1, y + hh + 1))
                    if S.occ[q].any() or S.txt[q].any():
                        continue
                    c = np.array([x + w / 2, y + hh / 2])
                    d = np.linalg.norm(np.maximum(np.maximum(np.array(a[:2]) - c, c - np.array(a[2:])), 0)) + 8 * i
                    edge = min(x - area[0], area[2] - x - w, y - area[1], area[3] - y - hh)
                    d += .25 * edge                                       # near the border, the middle is for the frames
                    if best is None or d < best[0]:
                        best = (d, b, u, words, L)
        if best is None:
            if not any(np.linalg.norm([self.up @ v.X, self.up @ v.Y]) > .99 for v in vs):
                any(np.linalg.norm([self.up @ v.X, self.up @ v.Y]) > .99 for v in getattr(self, 'all_views', vs)) or self.warn.append('GDT no view shows the print direction from the side, add one') if not any('print direction from' in w for w in self.warn) else None
                return True
            return False
        d, b, u, words, L = best
        if abs(u[0]) > .5:                                                # to the side
            y = b[3] - 3.6
            x0 = (b[0] + 1) if u[0] > 0 else b[2] - 1
            tip = np.array([x0 + u[0] * L, y])
            S.line([(x0, y), tip - u * 2.5], 1.0, '.1'); S.arrow(tip, u, 4.5)
            S.text(tip[0] + u[0] * 1.2, y, 'UP', 2.8, 'left' if u[0] > 0 else 'right', 'center', bold=True)
            for k in np.arange(1.5, L - 5, 1.6):
                S.line([(x0 + u[0] * k, y - 1.7), (x0 + u[0] * k, y + 1.7)], .13)
            for i, w in enumerate(words):
                S.text(b[0], b[1] + 2.9 * (1 - i), w, 2.0)
        else:
            x = b[0] + 2.5
            y0 = b[1] + 1 if u[1] > 0 else b[3] - 1
            tip = np.array([x, y0 + u[1] * L])
            S.line([(x, y0), tip - u * 2.5], 1.0, '.1'); S.arrow(tip, u, 4.5)
            S.text(x, tip[1] + u[1] * 1.2, 'UP', 2.8, 'center', 'bottom' if u[1] > 0 else 'top', bold=True)
            for k in np.arange(1.5, L - 5, 1.6):
                S.line([(x - 1.7, y0 + u[1] * k), (x + 1.7, y0 + u[1] * k)], .13)
            for i, w in enumerate(words):
                S.text(x + 3, y0 + u[1] * 5 - 2.9 * i, w, 2.0)
        S.txt[S._cells((b[0], b[1], b[2], b[3]))] = 1
        return True

    def frame(self, S, file):
        """column on the right: title block, notes, general tolerance"""
        W, H, R = S.w, S.h, self.R
        x0, x1 = W - 10 - R, W - 10
        S.line([(10, 10), (x1, 10), (x1, H - 10), (10, H - 10), (10, 10)], .7)
        S.line([(x0, 10), (x0, H - 10)], .35)
        u = 'not known' if self.up is None else ('+' if self.up[np.argmax(abs(self.up))] > 0 else '-') + 'XYZ'[int(np.argmax(abs(self.up)))] + ' of the part is UP'
        rows = [[('PART', self.part, 1)], [('MATERIAL', self.material(), .62), ('QTY PER GRIPPER', str(self.qty), .38)], [('PRINT', f'{u}, layers {D.fmt(self.layer)}', 1)],
                [('SCALE', D.scale_text(self.s) if abs(self.s * 1.5 - 1) > .01 else '1:1.5', .22), ('UNITS', 'mm', .16), ('STANDARD', 'ASME Y14.5-2018', .34), ('REV', self.opt.get('rev', 'A'), .1), ('SHEET', '1 of 1', .18)],
                [('FILE', file, .66), ('DATE', time.strftime('%Y-%m-%d'), .34)]]
        y = 10.0
        S.text(x0 + 2, y + 1.6, D.CREDIT, 2.0); S.text(x1 - 2, y + 1.6, self.opt.get('area') or self.A.T.NAME, 2.0, 'right')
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
                while D.text_width(D.us(t), b) * 1.04 > w - 3 and b > 1.5:
                    b -= .1
                S.text(x + 1.5, y + 1.4, t, b, bold=k == 'PART')
                x += w
            y += hh
            S.line([(x0, y), (x1, y)], .25)
        S.text(x0 + 2, y + 5.4, 'INSPECTION SHEET', 2.8, bold=True)
        S.text(x0 + 2, y + 1.8, 'Designed, not built', 2.4, bold=True)
        y += 10
        S.line([(x0, y), (x1, y)], .25)
        n = self.notes(file)
        h, ls = 2.2, []
        for i, t in enumerate(n):
            for j, q in enumerate(D.wrap(t, h, R - 9)):
                ls.append((f'{i + 1}.' if j == 0 else '', q))
        yy = H - 11
        if self.sch.general:
            yy = draw_general(S, self.sch, x0 + 2, yy, R - 4, 2.5)
            S.line([(x0, yy), (x1, yy)], .25)
        if self.sch.datums and yy - y > len(ls) * 3.6 + 12 + 5.4 * len(self.sch.datums):      # short list of the datums
            S.text(x0 + 2, yy - 4, 'DATUMS', 2.5, bold=True)
            yy -= 5.5
            for l, f, q in self.sch.datums:
                t = D.wrap(q.get('what') or f.name, 2.2, R - 13)[:2]
                hh = max(6.2, 3.4 * len(t) + 2)
                datum_box(S, l, x0 + 5.5, yy - hh / 2, 2.2)
                for i, w in enumerate(t):
                    S.text(x0 + 10.5, yy - hh / 2 + 1.7 * (len(t) - 1) - 3.4 * i, w, 2.2, va='center')
                yy -= hh
            S.line([(x0, yy - 1), (x1, yy - 1)], .25)
            yy -= 1
        if yy - 3.6 * len(ls) - 2 < y:
            raise GdtError('the notes do not fit in the column, shorten them')
        yy -= 1.5
        for a, q in ls:
            yy -= 3.6
            S.text(x0 + 2, yy, a, h); S.text(x0 + 6.5, yy, q, h)

    def notes(self, file):
        shape = self.opt.get('shape_file') or self.part.replace(' ', '_') + '.step'
        out = [f'{STANDARD}. Units mm.', 'The file {} in {} is the exact shape (basic). Take every size without a number from it.'.format(*reversed(shape.rsplit('/', 1))) if '/' in shape else f'The file {shape} is the exact shape (basic). Take every size without a number from it.']
        if self.sch.basic:
            out.append('A number in a box is basic: exact, ' + ('the frames give the tolerance.' if self.sch.rows else 'the frame for ALL OVER gives the tolerance.' if self.sch.general and self.sch.general[0] else 'without a tolerance.'))
        if self.sch.measure:
            out.append('Number in a circle: see the table on the last sheets.')
        out.append('Take off brim and strings first. Let the part cool and measure at room temperature, about 20 °C.')
        return out + list(self.opt.get('notes', ()))

    def write(self, path):
        from matplotlib.backends.backend_pdf import PdfPages
        raw = self.opt.get('views') or self.choose()
        groups = [t if isinstance(t, list) else [t] for t in raw]         # a list inside of views = these views share one sheet
        names = [t for g in groups for t in g]
        vs = self.all_views = [self.view(t) for t in names]
        self.groups = [[self.view(t) for t in g] for g in groups] if len(groups) < len(names) else None
        if len({v.name for v in vs}) < len(vs):
            raise GdtError('views: the same view twice')
        sheets = self.sheets(vs)
        for S, s in sheets:
            self.s = s
            self.frame(S, os.path.basename(path))
        ps = [S for S, _ in sheets]
        if self.sch.measure or self.sch.datums:
            ps += pages(self, self.sch)
        self.s = min(s for _, s in sheets)
        finish(ps, self.warn)
        with PdfPages(path, metadata=dict(Title=self.part, Author=D.CREDIT, Subject=self.STATUS)) as pdf:
            for p in ps:
                p.page(pdf)
        return ps

    def sheets(self, vs):
        """all views on one sheet, or one sheet per view when that is too small or too crowded"""
        sch = self.sch
        big = max(v.wh.max() for v in vs)
        want = min(1.0, 80 / big)                                         # a view should not be smaller than this
        first = self.compose(vs, sch.blocks, sch.flags, sch.basic) if len(vs) <= 4 and not self.groups else None
        if first and (self.s >= want * .74 or len(vs) == 1):
            return [(first[0], self.s)]
        one = (first[0], self.s) if first else None
        # split: each callout goes to the first view that shows it well
        jobs = {id(v): ([], [], []) for v in vs}
        def home(f, want_view, ok=lambda v: True):
            c = [(min((t['cost'] for t in self.P.get(v, f)), default=1e9) + (0 if len(jobs[id(v)][0]) < 5 else 6), i, v) for i, v in enumerate(vs) if (not want_view or same_view(v.name, want_view)) and ok(v)]
            c = [q for q in c if q[0] < 1e9]
            return min(c, key=lambda q: q[:2])[2] if c else vs[0]
        for b in sch.blocks:
            jobs[id(home(b.feat, b.view))][0].append(b)
        for q in sch.flags:
            jobs[id(home(q[1], q[2].get('view')))][1].append(q)
        for q in sch.basic:
            jobs[id(home(q['a'], q['view'], lambda v: abs(q['v'] @ v.N) < .02))][2].append(q)
        out = []
        for g in self.groups or [[v] for v in vs]:
            v = g[0]
            r = self.compose(g, *[[q for w in g for q in jobs[id(w)][k]] for k in range(3)])
            if r is None:
                if one:
                    self.warn.append('GDT the views do not fit one per sheet, all are on one small sheet')
                    return [one]
                raise GdtError(f'no room for the callouts of view {v.name}: {len(jobs[id(v)][0])} blocks. No room was left for {place.why}. Give more views, or fewer callouts')
            out.append((r[0], self.s))
        if one and min(s for _, s in out) <= one[1] * 1.05:
            return [one]
        return out


def finish(ps, warn):
    """sheet numbers, check for text on text"""
    for i, S in enumerate(ps):
        S.texts = [(*t[:2], re.sub(r'\d+ of \d+$', f'{i + 1} of {len(ps)}', t[2]), *t[3:]) if re.fullmatch(r'(.*sheet )?\d+ of \d+', t[2]) else t for t in S.texts]
        for t in S.overlaps():
            warn.append('text on text in the drawing, look at it: ' + t)
