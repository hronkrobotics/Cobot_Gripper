"""Tooth outlines for printed gears. Pure Python, so a part script can use it in Fusion too. Same tooth form as bought_motion.pinion().

    from gear2d import sector
    loop = sector(m=1.5, z=42, first=-3.95, spaces=17, thin=.2, hub=15.6)      a toothed sector, closed outline around the axis (0, 0)
"""
import math

ALPHA = math.radians(20.0)
RHO = 0.38                                                             # tip round of the cutter, times the module. Up to 0.47 fits and makes the tooth stronger


def inv(a):
    return math.tan(a) - a


def space(m, z, thin, n_f=6, n_i=7, rho=RHO):
    """half of one tooth space from the root to the tip: (angle from the middle of the space, radius), first the round root, then the involute.
    thin = play: the space is this much wider than the tooth of a perfect gear, measured along the pitch circle"""
    r, ra, rb = m * z / 2, m * z / 2 + m, m * z / 2 * math.cos(ALPHA)
    ro = rho * m
    yc = 1.25 * m - ro
    xc = (math.pi * m / 4 + thin / 2) - yc * math.tan(ALPHA) - ro / math.cos(ALPHA)
    f0, f1 = -xc / r, (yc / math.tan(ALPHA) - xc) / r
    root = []
    for i in range(n_f):
        f = f0 + (f1 - f0) * (i / (n_f - 1)) ** 1.6
        cx, cy = xc + r * f, -yc
        q = math.hypot(cx, cy)
        px, py = cx + ro * cx / q, r + cy + ro * cy / q
        root.append((math.atan2(px, py) - f, math.hypot(px, py)))
    dp = (math.pi * m / 2 + thin) / 2 / r
    s0, s1 = math.sqrt(max(root[-1][1] ** 2 - rb * rb, 0)), math.sqrt(ra * ra - rb * rb)
    flank = []
    for i in range(n_i):
        R = math.hypot(rb, s0 + (s1 - s0) * i / (n_i - 1))
        flank.append((dp + inv(math.acos(min(1, rb / R))) - inv(ALPHA), R))
    if abs(flank[0][0] - root[-1][0]) * root[-1][1] > 2e-3:
        raise ValueError('root and flank do not meet')
    root[-1] = flank[0]
    return root, flank


def sector(m, z, first, spaces, thin, hub, rho=RHO):
    """closed outline: teeth between `spaces` tooth spaces, the highest one has its middle at the angle `first` (degrees), the others follow clockwise.
    Both ends stop in the middle of a tooth space, from there straight to the hub circle (radius hub), which closes the outline round the back"""
    root, flank = space(m, z, thin, rho=rho)
    step = 2 * math.pi / z
    P = lambda a, R: (R * math.cos(a), R * math.sin(a))
    hi = math.radians(first)
    lo = hi - (spaces - 1) * step
    r0 = root[0][1]
    loop = [('M', P(lo, hub)), ('L', P(lo, r0))]
    for k in range(spaces - 1):                                        # one tooth after the other, counter-clockwise
        o, e = lo + k * step, lo + (k + 1) * step
        loop.append(('A', P(o + root[0][0] / 2, r0), P(o + root[0][0], r0)))
        loop.append(('S', [P(o + a, R) for a, R in root[1:]]))
        loop.append(('S', [P(o + a, R) for a, R in flank[1:]]))
        loop.append(('A', P((o + e) / 2, flank[-1][1]), P(e - flank[-1][0], flank[-1][1])))
        loop.append(('S', [P(e - a, R) for a, R in flank[::-1][1:]]))
        loop.append(('S', [P(e - a, R) for a, R in root[::-1][1:]]))
        loop.append(('A', P(e - root[0][0] / 2, r0), P(e, r0)))
    loop.append(('L', P(hi, hub)))
    back = hi + (2 * math.pi - (hi - lo)) / 2
    loop.append(('A', P(back, hub), P(lo, hub)))
    return loop
