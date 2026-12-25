"""Positions and directions as (origin, x axis, y axis, z axis), lengths in mm. Pure Python."""
import math

I = ((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
XP, XM, YP, YM, ZP, ZM = (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def frame(o, z=ZP, x=None):
    """frame at o whose Z axis points along z (a unit vector); x is chosen when not given"""
    if x is None:
        x = (1, 0, 0) if abs(z[0]) < 0.9 else (0, 1, 0)
    y = cross(z, x)
    n = math.sqrt(sum(c * c for c in y))
    y = tuple(c / n for c in y)
    x = cross(y, z)
    return (tuple(map(float, o)), tuple(map(float, x)), tuple(map(float, y)), tuple(map(float, z)))


def at(x=0, y=0, z=0):
    return ((float(x), float(y), float(z)),) + I[1:]


def apply(f, v, vector=False):
    o, x, y, z = f
    b = (0, 0, 0) if vector else o
    return tuple(b[i] + x[i] * v[0] + y[i] * v[1] + z[i] * v[2] for i in range(3))


def mul(a, *more):
    """frame b given inside frame a (then c inside b, and so on)"""
    for b in more:
        a = (apply(a, b[0]), apply(a, b[1], True), apply(a, b[2], True), apply(a, b[3], True))
    return a


def inverse(f):
    o, x, y, z = f
    n = lambda v: tuple(sum(v[i] * q[i] for i in range(3)) for q in (x, y, z))
    return (tuple(-c for c in n(o)), (x[0], y[0], z[0]), (x[1], y[1], z[1]), (x[2], y[2], z[2]))


def _cs(d):
    return math.cos(math.radians(d)), math.sin(math.radians(d))


def rot_x(deg, o=(0, 0, 0)):
    c, s = _cs(deg)
    return (tuple(map(float, o)), (1.0, 0.0, 0.0), (0.0, c, s), (0.0, -s, c))


def rot_y(deg, o=(0, 0, 0)):
    """+ turns local +Z toward +X"""
    c, s = _cs(deg)
    return (tuple(map(float, o)), (c, 0.0, -s), (0.0, 1.0, 0.0), (s, 0.0, c))


def rot_z(deg, o=(0, 0, 0)):
    c, s = _cs(deg)
    return (tuple(map(float, o)), (c, s, 0.0), (-s, c, 0.0), (0.0, 0.0, 1.0))


FLIP = rot_z(180)                                # the twin on the other side of a part that is symmetric under a half turn about Z


def matrix4(f):
    o, x, y, z = f
    return [[x[0], y[0], z[0], o[0]], [x[1], y[1], z[1], o[1]], [x[2], y[2], z[2], o[2]], [0, 0, 0, 1]]
