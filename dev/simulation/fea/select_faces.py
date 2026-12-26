"""Choosing faces by geometry. A selector is a small object; combine them with  &  (both)  |  (either)  -  (without).

    Plane(y=-19.5)                             flat faces in the plane y = -19.5            side=+1 or -1: only faces that look to + or - y
    Plane(normal=(0, .7, .7), at=(0, 3, 5))    tilted flat face
    Cyl('y', at=(21, 0), r=1.5)                round face, axis along y through (x, z) = (21, 0)       span=(-31, -27): only this part of the axis
    Ring('y', at=(21, 21), on=-27.5, r=(1.7, 2.9))   ring on the plane y = -27.5: area under a screw head or washer
    Rect('y', on=-19.5, x=(-10, 10), z=(0, 20))      rectangle on a plane: area of a rail block, a clamp, a pad
    Box(x=(0, 10), z=(None, 5))                everything inside a box
    All()                                      the whole surface
    sel.of('Knuckle')                          only faces of one body

at = the two other coordinates in alphabetical order: axis x -> (y, z), y -> (x, z), z -> (x, y).
Ring and Rect are cut into the surface before meshing, so their edge is exact. The other selectors take whole elements.
"""
import numpy as np

AX = {'x': 0, 'y': 1, 'z': 2}


def _others(i):
    return [k for k in range(3) if k != i]


class Tri:
    """surface triangles: corner points p (m, 3, 3), unit normals n, centres c, body number b, kind of the CAD face (1 flat, 2 cylinder, 0 other or not known)"""

    def __init__(self, p, b, names, kind=None):
        self.p, self.b, self.names = p, b, names
        self.kind = np.zeros(len(p), int) if kind is None else kind
        n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
        self.area = np.linalg.norm(n, axis=1) / 2
        self.n = n / np.maximum(2 * self.area, 1e-30)[:, None]
        self.c = p.mean(1)


class Sel:
    tol = 0.01

    def parts(self):
        return [self]

    def __and__(self, o): return _Both(self, o, '&')
    def __or__(self, o): return _Both(self, o, '|')
    def __sub__(self, o): return _Both(self, o, '-')
    def of(self, *names): return _Of(self, names)


class _Both(Sel):
    def __init__(self, a, b, op):
        self.a, self.b, self.op = a, b, op

    def parts(self): return self.a.parts() + self.b.parts()
    def __repr__(self): return f'({self.a} {self.op} {self.b})'

    def mask(self, t):
        a, b = self.a.mask(t), self.b.mask(t)
        return a & b if self.op == '&' else a | b if self.op == '|' else a & ~b


class _Of(Sel):
    def __init__(self, a, names):
        self.a, self.names = a, names

    def parts(self): return self.a.parts()
    def __repr__(self): return f'{self.a}.of{self.names}'

    def mask(self, t):
        for n in self.names:
            if n not in t.names:
                raise KeyError(f'no body {n!r}, there are {t.names}')
        return self.a.mask(t) & np.isin(t.b, [t.names.index(n) for n in self.names])


class All(Sel):
    def mask(self, t): return np.ones(len(t.c), bool)
    def __repr__(self): return 'All()'


class Plane(Sel):
    def __init__(self, x=None, y=None, z=None, side=0, normal=None, at=None):
        if normal is None:
            i, v = next((k, q) for k, q in enumerate((x, y, z)) if q is not None)
            normal, at = np.eye(3)[i], np.eye(3)[i] * v
            self.text = f'Plane({"xyz"[i]}={v:g}{", side=%+d" % side if side else ""})'
        else:
            self.text = f'Plane(normal={tuple(normal)}, at={tuple(at)})'
        self.n = np.asarray(normal, float) / np.linalg.norm(normal)
        self.d, self.side = float(self.n @ np.asarray(at, float)), side

    def __repr__(self): return self.text

    def mask(self, t):
        k = t.n @ self.n
        return (t.kind != 2) & (np.abs(t.p @ self.n - self.d).max(1) < self.tol) & ((np.abs(k) if not self.side else k * self.side) > 0.99)


class Cyl(Sel):
    def __init__(self, axis, at, r, span=None):
        self.i, self.at, self.r, self.span = AX[axis], np.asarray(at, float), float(r), span
        self.text = f"Cyl('{axis}', at={tuple(at)}, r={r:g}{f', span={span}' if span else ''})"

    def __repr__(self): return self.text

    def point(self):
        p = np.zeros(3)
        p[_others(self.i)] = self.at
        if self.span:
            p[self.i] = sum(self.span) / 2
        return p

    def mask(self, t):
        o = _others(self.i)
        m = np.abs(np.linalg.norm(t.p[:, :, o] - self.at, axis=2) - self.r).max(1) < self.tol
        m &= t.kind != 1                                             # the flat of a D-shaped hole has its corners on the circle too
        m &= np.abs(t.n[:, self.i]) < 0.7                            # flat elements on a round face lean a little; end faces are at 1
        if self.span:
            c = t.c[:, self.i]
            m &= (c > min(self.span)) & (c < max(self.span))
        return m


class Ring(Sel):
    """ring on a plane; r = (inner, outer), or one number for a full disc"""

    def __init__(self, axis, at, on, r, side=0):
        self.i, self.at, self.on, self.side = AX[axis], np.asarray(at, float), float(on), side
        self.r = tuple(map(float, r)) if np.ndim(r) else (0.0, float(r))
        self.text = f"Ring('{axis}', at={tuple(np.round(at, 3))}, on={on:g}, r={self.r})"

    def __repr__(self): return self.text

    def point(self):
        p = np.zeros(3)
        p[_others(self.i)], p[self.i] = self.at, self.on
        return p

    def mask(self, t):
        o = _others(self.i)
        d = np.linalg.norm(t.p[:, :, o] - self.at, axis=2)
        e = 0.02
        k = t.n[:, self.i]
        inside = (d.max(1) < self.r[0] + e) & (self.r[0] > 0)       # all three corners on the inner circle: lies in the hole of the ring
        return (~inside & (np.abs(t.p[:, :, self.i] - self.on).max(1) < self.tol) & ((np.abs(k) if not self.side else k * self.side) > 0.99) &
                (d.min(1) > self.r[0] - e) & (d.max(1) < self.r[1] + e))


class Rect(Sel):
    def __init__(self, axis, on, x=None, y=None, z=None, side=0):
        self.i, self.on, self.side = AX[axis], float(on), side
        self.lim = [(x, y, z)[k] for k in _others(self.i)]
        if any(q is None for q in self.lim):
            raise ValueError('Rect needs both ranges in its plane')
        self.text = f"Rect('{axis}', on={on:g}, {', '.join('%s=%s' % ('xyz'[k], (x, y, z)[k]) for k in _others(self.i))})"

    def __repr__(self): return self.text

    def mask(self, t):
        k = t.n[:, self.i]
        m = (np.abs(t.p[:, :, self.i] - self.on).max(1) < self.tol) & ((np.abs(k) if not self.side else k * self.side) > 0.99)
        for j, (a, b) in zip(_others(self.i), self.lim):
            m &= (t.p[:, :, j].min(1) > min(a, b) - 0.02) & (t.p[:, :, j].max(1) < max(a, b) + 0.02)
        return m


class Box(Sel):
    def __init__(self, x=None, y=None, z=None):
        self.lim = (x, y, z)

    def __repr__(self): return 'Box(' + ', '.join(f'{n}={q}' for n, q in zip('xyz', self.lim) if q is not None) + ')'

    def mask(self, t):
        m = np.ones(len(t.c), bool)
        for i, q in enumerate(self.lim):
            if q is not None:
                if q[0] is not None:
                    m &= t.p[:, :, i].min(1) > q[0] - 0.02
                if q[1] is not None:
                    m &= t.p[:, :, i].max(1) < q[1] + 0.02
        return m
