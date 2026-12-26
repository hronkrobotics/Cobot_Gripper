"""Small, fine models of the weak spots of the two shells of OLGA Rail. Calculated, not tested. Uses dev/simulation/fea. fem_body.py is too coarse there (elements of 5 to 8 mm on walls of 2.4).

    python fem_local.py foot            the wall round one side screw with its metal strip, 211 N on the screw (= 100 N sideways on one fingertip, hand open, from fem_body.py)
    python fem_local.py open            wall behind the open rubber stop
    python fem_local.py closed          wall behind the closed rubber stop
    python fem_local.py lip             the lip over the rail, 50 N of a thumb on its edge, in the middle
Model: the real shell, a piece is cut out and held at the cut. The strip is glued with its back, its top and its end. Stop loads: 118 N = 2.4 N m of the motor and the springs, 292 N = 7 N m without the springs.
Results go to shots/fem_local_*.json. "corner" and "support" values next to a sharp edge grow with a finer mesh, they are no true numbers."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '../../dev/simulation/fea'), os.path.join(HERE, '../common'), os.path.join(HERE, '../cadkit')]
import params as D                                                     # noqa: E402
import params_body as P                                                # noqa: E402

OUT = os.path.join(HERE, 'shots')


def box(x0, x1, y0, y1, z0, z1):
    from build123d import Box, Pos
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def piece(name, b, **params):
    """part of a shell inside the box b; params: other sizes, for example {'params_body.XI': 75.4}"""
    from geometry import solid
    s = solid('rail/parts_body.py:' + name, params={'params_body.WORD_H': 0} | params)
    return max((s & b).solids(), key=lambda q: q.volume)


def show(r, n):
    r.save(n, folder=OUT)
    d = json.load(open(os.path.join(OUT, n + '.json')))
    print(d['meshes'])
    for c, v in d['cases'].items():
        print('CASE', c)
        for f in ('along layers', 'across layers', 'von Mises'):
            for z in ('free', 'support', 'corner'):
                q = v['used'].get(f, {}).get(z)
                if q:
                    print('   ', f, z, [(w['body'], round(w['MPa'], 1), [round(x, 1) for x in w['at']]) for w in q[:4]])


def foot(F=211.0):
    from build123d import Cone, Cylinder, Pos, Rot
    from fea import Cyl, Model, Plane
    import olga_shared as S
    k = S.STRIP
    g = piece('Back Shell', box(30, 41, -26, 0, 0, 34), **{'olga_shared.STRIP.gap': 0.0, 'olga_shared.STRIP.glue': 0.0})
    m = Model('Foot of the shell round one side screw')
    m.add('shell', g, 'petcf', layers='y')
    y, z, t = S.SIDE_Y[1], S.SIDE_Z + S.SIDE_UP, k['t']
    s = box(40 - t, 40, y - k['l'] / 2, 0, z - k['h'] / 2, z + k['h'] / 2) - Pos(38, y, z) * Rot(0, 90, 0) * Cylinder(2.15, 12) - Pos(38.75, y, z) * Rot(0, 90, 0) * Cone(2.15, 4.4, 2.3)
    m.add('strip', s.solids()[0], '6061')
    m.fix(Plane(z=34).of('shell'), name='cut above')
    m.fix(Plane(y=-26).of('shell'), name='cut beside')
    m.bearing(Cyl('x', at=(y, z), r=2.15, span=(40 - t, 40)).of('strip'), (0, 0, -F), case=f'body pulled up, {F:.0f} N on the screw')
    show(m.run(size=1.8, meshes=2, max_dof=260000), 'fem_local_foot')


def stop(which, **params):
    from fea import Model, Plane, Rect
    o = which == 'open'
    g = piece('Front Shell', box(48, 81, 0, 37, 58, 110) if o else box(-81, -48, 0, 37, 58, 110), **params)
    m = Model(f'Wall behind the {which} stop')
    m.add('shell', g, 'petcf', layers='y')
    m.fix(Plane(x=48 if o else -48), name='cut')
    q = params.get('params.STOP_OPEN' if o else 'params.STOP_CLOSED', D.STOP_OPEN if o else D.STOP_CLOSED)
    x = params['params_body.STOP']['x'] if 'params_body.STOP' in params else P.STOP['x']
    m.force(Rect('x', on=x if o else D.END_PAD - P.XI, y=q['y'], z=q['z']), (292.0 if o else -292.0, 0, 0), case='292 N')
    m.combine('118 N', **{'292 N': 118 / 292})
    r = m.run(size=2.2, meshes=2, max_dof=260000)
    show(r, 'fem_local_' + which)


def lip(x=0.0, name='fem_local_lip', **params):
    from fea import Model, Plane, Rect
    g = piece('Front Shell', box(-40, 40, 0, 37, 84, 110), **params)
    m = Model('Lip over the rail, thumb on its edge')
    m.add('shell', g, 'petcf', layers='y')
    m.fix(Plane(z=84), name='cut')
    m.force(Rect('z', on=P.TOP_Z, x=(x - 10, x + 10), y=(P.LIP_Y + .1, 22.6)), (0, 0, -50.0), case='thumb 50 N')
    r = m.run(size=2.0, meshes=2, max_dof=260000)
    show(r, name)
    return r


if __name__ == '__main__':
    a = sys.argv[1:] or ['foot']
    if a[0] == 'foot':
        foot()
    elif a[0] == 'lip':
        lip()
    else:
        stop(a[0])
