"""Owner DRIVE: small mathematics for the part scripts of the drive. Pure Python: outlines and the room that moving parts need"""
import math

import params as P

OPS = [-4 + 2 * i for i in range(73)]                                    # openings -4 to 140


def seen_from(o, pivot):
    """motor axis in the frame of an arm (x across, z along) at the opening o"""
    u, v = P.dirs(P.theta(o))
    dx, dz = -pivot[0], P.MZ - pivot[1]
    return dx * u[0] + dz * u[1], dx * v[0] + dz * v[1]


def top_of(r, pivot, x):
    """highest place (z in the arm frame) that a circle of radius r round the motor axis reaches at x, over all openings"""
    w = [(q[1] + math.sqrt(r * r - (x - q[0]) ** 2)) for q in (seen_from(o, pivot) for o in OPS) if abs(x - q[0]) < r]
    return max(w)


def side_of(r, pivot, z):
    """the same to the side: biggest x at the height z"""
    w = [(q[0] + math.sqrt(r * r - (z - q[1]) ** 2)) for q in (seen_from(o, pivot) for o in OPS) if abs(z - q[1]) < r]
    return max(w)


def arc(cx, cy, r, a0, a1):
    """middle and end point of an arc, for ('A', middle, end)"""
    f = lambda a: (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
    return f((a0 + a1) / 2), f(a1)


def sector(r0, r1, mid, half, n=1, c=(0.0, 0.0)):
    """ring pieces between the radii r0 and r1, 2 x half degrees wide, n of them round the circle"""
    out = []
    for k in range(n):
        m = mid + 360 * k / n
        p = lambda r, a: (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)))
        out.append([('M', p(r0, m - half)), ('L', p(r1, m - half)), ('A', p(r1, m), p(r1, m + half)), ('L', p(r0, m + half)), ('A', p(r0, m), p(r0, m - half))])
    return out


def round_at(r, n=3, a0=0.0, c=(0.0, 0.0)):
    return [(c[0] + r * math.cos(math.radians(a0 + 360 * k / n)), c[1] + r * math.sin(math.radians(a0 + 360 * k / n))) for k in range(n)]


def band(side, w=None):
    """outline of a groove (x, z of the world): centre line, half the width to both sides, round ends"""
    c = P.groove(side, 91)
    h = (w or P.GROOVE_W) / 2
    n = len(c)
    nor = []
    for i in range(n):
        a, b = c[max(i - 1, 0)], c[min(i + 1, n - 1)]
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        nor.append((-(b[1] - a[1]) / l, (b[0] - a[0]) / l))
    w_ = lambda q: (q[0], q[1] + P.MZ)
    L = [w_((c[i][0] + h * nor[i][0], c[i][1] + h * nor[i][1])) for i in range(n)]
    Q = [w_((c[i][0] - h * nor[i][0], c[i][1] - h * nor[i][1])) for i in range(n)]
    e1 = w_((c[-1][0] + h * nor[-1][1], c[-1][1] - h * nor[-1][0]))
    e0 = w_((c[0][0] - h * nor[0][1], c[0][1] + h * nor[0][0]))
    return [('M', L[0]), ('S', L[1:]), ('A', e1, Q[-1]), ('S', Q[::-1][1:]), ('A', e0, L[0])]


def groove_ends(side):
    """[(x, z, direction in degrees)] of the two round ends of a groove, relative to the motor axis: closed end, open end"""
    c = P.groove(side, 361)
    d = lambda a, b: math.degrees(math.atan2(a[1] - b[1], a[0] - b[0]))
    return [(*c[0], d(c[0], c[2])), (*c[-1], d(c[-1], c[-3]))]


def lever_end():
    """roller in the frame of the right inner arm"""
    g = math.radians(P.LEV_G)
    return P.LEV_R * math.sin(g), -P.LEV_R * math.cos(g)
