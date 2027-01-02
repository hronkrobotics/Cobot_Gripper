"""Stress in one printed tooth of the sector of OLGA Iris. Calculated, not tested. Uses dev/simulation/fea.

    python fem_tooth.py
A slice 2 mm thick of three teeth with the real outline (common/gear2d.py), held on the inside, far from the teeth. It gets its share of 100 N that lie on the width that the pinion covers.
100 N along the pitch circle on one tooth alone: "flank" where a tooth carries everything in a perfect gear, "tip" at its tip, for a badly printed neighbour.
The layers lie flat in the plane of the gear, so a tooth is bent along its layers. Result: shots/fem_tooth.json"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '../../dev/simulation/fea'), os.path.join(HERE, '../common'), os.path.join(HERE, '../cadkit')]
import params as D                                                     # noqa: E402

B = min(D.SEC_Z[1], D.PIN_Z[1]) - D.SEC_Z[0]
T = 2.0
AL = math.radians(20)


def contact():
    """radii on the gear: end of the contact (tip) and the highest place where one tooth is alone; contact ratio"""
    ra1, rb1, ra2, rb2 = D.RP + D.M, D.RP * math.cos(AL), D.RS + D.M, D.RS * math.cos(AL)
    pb = math.pi * D.M * math.cos(AL)
    e2 = math.sqrt(ra2 ** 2 - rb2 ** 2)
    z = math.sqrt(ra1 ** 2 - rb1 ** 2) + e2 - (D.RP + D.RS) * math.sin(AL)
    return ra2, math.hypot(rb2, e2 - (z - pb)), z / pb


def run():
    import gear2d
    from build123d import Polygon, extrude
    from fea import Box, Cyl, Model
    st = math.radians(D.STEP)
    root, flank = gear2d.space(D.M, D.ZS, D.THIN, n_f=7, n_i=9, rho=D.ROOT)
    half = root + flank[1:]                                            # from the middle of a space to the tip
    pts = []
    for k in range(-1, 2):                                             # three teeth, the middle one at +x
        o, e = (k - .5) * st, (k + .5) * st
        pts += [(o + a, r) for a, r in half] + [(e - a, r) for a, r in half[::-1]]
    pts = [p for i, p in enumerate(pts) if i == 0 or abs(p[0] - pts[i - 1][0]) + abs(p[1] - pts[i - 1][1]) > 1e-9]
    w = 1.5 * st
    ring = [(24.0, w - 2 * w * i / 6) for i in range(7)]
    xy = [(r * math.cos(a), r * math.sin(a)) for a, r in pts] + [(r * math.cos(a), r * math.sin(a)) for r, a in ring]
    body = extrude(Polygon(*xy, align=None), T)
    m = Model('One tooth of OLGA Iris, 100 N')
    m.add('Teeth', body, 'petcf', layers='z')
    m.fix(Box(x=(22.0, 24.02)), name='rest of the sector')
    tip, one, ratio = contact()
    side = [(r * math.cos(st / 2 - a), r * math.sin(st / 2 - a), r) for a, r in flank]         # the flank of the middle tooth, root to tip
    for case, want in (('flank', one), ('tip', tip)):
        i = max(k for k in range(len(side) - 1) if side[k][2] <= want - 1e-6)
        (x0, y0, r0), (x1, y1, r1) = side[i], side[i + 1]
        m.remote(Box(x=(x0 - .02, x1 + .02), y=(min(y0, y1) - .02, max(y0, y1) + .02)), point=((x0 + x1) / 2, (y0 + y1) / 2, T / 2), F=(-100 * math.tan(AL) * T / B, -100 * T / B, 0), case=case, name=f'{case}, r {r0:.2f} to {r1:.2f}')
    fillet = min(half, key=lambda p: abs(p[1] - (D.RS - D.M - .05)))
    spots = [((fillet[1] * math.cos(st / 2 - fillet[0]), s * fillet[1] * math.sin(st / 2 - fillet[0]), T / 2), 1.6, .22) for s in (1, -1)]
    r = m.run(size=1.0, smallest=.25, curvature=4, refine=spots, meshes=2, finer=.8, max_dof=200000, near=.4)
    out = os.path.join(HERE, 'shots')
    r.save('fem_tooth', folder=out)
    d = json.load(open(os.path.join(out, 'fem_tooth.json'), encoding='utf8'))
    print(f'contact ratio {ratio:.2f}, one tooth alone up to r {one:.2f}, tip {tip:.2f}, width {B:.1f}')
    for case, v in d['cases'].items():
        for kind, z in v['used'].items():
            print(case, kind, {p: [(round(e['MPa'], 1), [round(x, 1) for x in e['at']]) for e in z.get(p, [])[:3]] for p in ('free', 'support', 'corner')})
        print('   ', {k: q.get('moves_mm') for k, q in v.get('stiffness', {}).items()})
    Y = B * D.M / 100
    print(f'by hand: Lewis with the load at the tip {100 / (B * D.M * .39):.1f} MPa, VDI 2736 with two teeth sharing {100 / (B * D.M) * 2.4 * (.25 + .75 / ratio):.1f} MPa')


if __name__ == '__main__':
    run()
