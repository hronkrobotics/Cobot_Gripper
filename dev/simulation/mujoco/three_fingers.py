"""Three round fingers of OLGA Iris around a part that is not round.

The three fingers always stand at the corners of a triangle with equal sides. Seen along the fingers, a box is a rectangle, and so is a round
part that lies on its side. For every turn of the hand there is one place and one opening where all three fingers touch that rectangle.
grips() finds them and says how much friction each one needs, so that the three forces can hold each other.

    python three_fingers.py            table for the parts of the bins        python three_fingers.py 50 25     one rectangle, mm
"""
import functools
import math
import sys

import numpy as np

THIRD = 2 * math.pi / 3
STEP = 10                                                                # degrees between the turns that are tried. The turns where the opening is smallest come on top


def outside(P, h):
    """distance of the points P (..., 2) from a rectangle with the half sizes h, negative inside, and the direction away from it"""
    s, v = np.where(P < 0, -1.0, 1.0), np.abs(P) - h
    out = np.maximum(v, 0)
    d = np.hypot(out[..., 0], out[..., 1])
    first = v[..., 0] > v[..., 1]
    n = np.where((d > 1e-9)[..., None], out / np.maximum(d, 1e-9)[..., None], np.stack([first, ~first], -1).astype(float)) * s
    return np.where(d > 1e-9, d, np.maximum(v[..., 0], v[..., 1])), n


def directions(th):
    """from the middle of the hand to the three fingers, first finger at the angle th"""
    a = np.asarray(th)[:, None] + np.arange(3) * THIRD
    return np.stack([np.cos(a), np.sin(a)], -1)


def close(h, r, th):
    """middle of the hand x, y and way from there to the middle of a finger, so that all three fingers (radius r) touch the rectangle.
    Newton steps, made shorter when they do not help. Returns them, the largest error that is left, and the directions away from the part"""
    D, n_ = directions(th), len(th)
    best, err = np.zeros((n_, 3)), np.full(n_, np.inf)
    for start in ((0, 0), (.35, 0), (-.35, 0), (0, .35), (0, -.35)):
        x = np.column_stack([np.full(n_, start[0] * h[0]), np.full(n_, start[1] * h[1]), np.full(n_, math.hypot(*h) + r)])

        def miss(x):
            d, n = outside(x[:, None, :2] + x[:, 2, None, None] * D, h)
            return d - r, n
        F, n = miss(x)
        for _ in range(60):
            J = np.concatenate([n, (n * D).sum(-1)[..., None]], -1) + np.eye(3) * 1e-9
            weak = np.abs(np.linalg.det(J)) < 1e-6
            J[weak] += np.eye(3) * .05
            dx = np.linalg.solve(J, -F[..., None])[..., 0]
            dx *= np.minimum(1, max(h) / np.maximum(np.abs(dx).max(1), 1e-12))[:, None]
            now, todo = np.abs(F).max(1), np.ones(n_, bool)
            y, Fy, ny = x + dx * .05, *miss(x + dx * .05)
            for k in (1.0, .5, .25, .12):
                z = x + dx * k
                Fz, nz = miss(z)
                ok = todo & (np.abs(Fz).max(1) < now * (1 - .1 * k) + 1e-12)
                y[ok], Fy[ok], ny[ok] = z[ok], Fz[ok], nz[ok]
                todo &= ~ok
            x, F, n = y, Fy, ny
            if np.abs(F).max() < 1e-9:
                break
        e = np.abs(F).max(1)
        better = e < err
        best[better], err[better] = x[better], e[better]
        if err.max() < 1e-7:
            break
    P = best[:, None, :2] + best[:, 2, None, None] * D
    return best, err, outside(P, h)[1]


def friction(Q, n, size):
    """smallest friction at which three forces at the points Q, pushing against the directions n, can be in balance. Three forces that
    hold each other meet in one point: many such points are tried. 9 = not possible"""
    a = np.arange(0, 2 * math.pi, math.pi / 60)
    s = np.array([0, .05, .1, .15, .2, .3, .4, .5, .65, .8, 1, 1.3, 1.7, 2.3, 3.5, 6, 12, 40, 400]) * size
    X = (s[:, None, None] * np.stack([np.cos(a), np.sin(a)], -1)).reshape(-1, 2)
    cross = lambda a, b: a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]
    out = np.empty(len(Q))
    for k in range(len(Q)):
        v, into = X[None] - Q[k][:, None], -n[k][:, None]
        along, beside = (v * into).sum(-1), cross(v, into)
        tan = np.abs(beside) / np.maximum(np.abs(along), 1e-12)
        e = v * np.where(along < 0, -1, 1)[..., None]
        e = e / np.maximum(np.linalg.norm(e, axis=-1), 1e-12)[..., None]
        S = np.stack([cross(e[1], e[2]), cross(e[2], e[0]), cross(e[0], e[1])])      # size of each force
        ok = (S > -1e-9).all(0) | (S < 1e-9).all(0)
        out[k] = np.where(ok, tan.max(0), 9.0).min()
    return out


@functools.lru_cache(None)
def grips(a, b, r=8.5):
    """all useful turns for a rectangle a x b mm. Each: th = angle from side a to the first finger, x = middle of the hand seen from the middle
    of the rectangle, w = opening, Q = the three points where the fingers touch, n = directions away from the part, mu = friction that is needed"""
    h = np.array([a, b]) / 2
    fine = np.radians(np.arange(0, 120, 1.0))
    x, err, _ = close(h, r, fine)
    R = np.where(err < 1e-6, x[:, 2], np.nan)
    with np.errstate(invalid='ignore'):
        low = (R <= np.roll(R, 1)) & (R <= np.roll(R, -1))
    th = fine[low | (np.arange(120) % STEP == 0)]
    x, err, n = close(h, r, th)
    D = directions(th)
    Q = x[:, None, :2] + x[:, 2, None, None] * D - r * n
    ok = (err < 1e-6) & ((n * D).sum(-1) > .15).all(1)                     # a finger that would have to come from behind the part is no grip
    mu = friction(Q, n, max(h))
    return [dict(th=float(th[k]), x=x[k, :2], w=2 * (x[k, 2] - r), Q=Q[k], n=n[k], mu=float(mu[k])) for k in np.flatnonzero(ok & (mu < .5))]


if __name__ == '__main__':
    import time
    import common
    if len(sys.argv) > 2:
        L = [('', float(sys.argv[1]), float(sys.argv[2]))]
    else:
        L = []
        for p in common.load('parts')['parts']:
            s = p['size']
            L += [(p['name'], s[0], s[1]), (p['name'], s[0], s[2]), (p['name'], s[1], s[2])] if p['shape'] == 'box' else [(p['name'] + ', lying', s[-1] * (.7 if p['shape'] == 'bottle' else 1), s[0])]
    for name, a, b in L:
        t = time.time()
        G = sorted(grips(a, b), key=lambda g: g['mu'])
        print(f'{name:14s} {a:g} x {b:g}: {len(G)} turns, opening {min(g["w"] for g in G):.0f} to {max(g["w"] for g in G):.0f} mm, best ' +
              ', '.join(f'{math.degrees(g["th"]):.0f}° needs {g["mu"]:.2f} at {g["w"]:.0f} mm' for g in G[:3]) + f'   ({time.time() - t:.2f} s)')
