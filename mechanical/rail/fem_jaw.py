"""Strength and stiffness of the Jaw of OLGA Rail, owner RAIL DRIVE. Calculated, not tested. Uses simulation/fea.

    python fem_jaw.py [opening] [max unknowns] [pic]          0 = closed (rack held near its right end), 140 = open (near its left end)
Model: the real jaw. Two steel blocks are screwed to it at their four shim washers. Each block stands on its two rows of balls, 4.6 above and below the middle of the rail, elastic
like an MGN9C with Z0 preload (37 N/um, HIWIN EU catalogue), free along the rail.
The rack is a steel bar that is joined to the jaw only round its three screws, the pinion holds it along x. The finger presses on the seat, forces act at the fingertip.
Not in it: bending of rail and shell (fem_body.py), the finger itself, screws, play. Results go to shots/fem_jaw_*.json and .png
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '../../simulation/fea'), os.path.join(HERE, '../common'), os.path.join(HERE, '../cadkit')]
import params as P                                                     # noqa: E402
OUT = os.path.join(HERE, 'shots')
K_BLOCK = 37e3                                                         # N/mm, one block


def run(o=0.0, source='rail/parts_drive.py:Jaw', name=None, max_dof=260000, size=1.8, meshes=2, pic=False):
    from fea import Model, Rect, Ring
    from build123d import Box, Pos
    m = Model(f'Jaw of OLGA Rail, opening {o:g}')
    m.add('jaw', source, '6061')
    x0, x1 = P.RACK_X - P.RACK_L / 2, P.RACK_X + P.RACK_L / 2
    y0, y1, (z0, z1) = P.RACK_Y + 1.25, P.RACK_BACK, P.RACK_Z
    m.add('rack', Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0), 'steel')
    m.screws('jaw', 'rack', [Ring('z', at=(x, P.RACK_SCREW_Y), on=z1, r=(1.35, 2.2)) for x in P.RACK_HOLES])
    for i, x in enumerate(P.BLK_X):
        ya, zc, B = P.JAW_Y[1], P.RAIL_Z, lambda x0, x1, y0, y1, z0, z1: Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)
        m.add(f'block {i + 1}', B(x - 9.45, x + 9.45, ya, ya + 8, zc - 10, zc + 10) - B(x - 10, x + 10, ya + 3.5, ya + 9, zc - 4.6, zc + 4.6), 'steel')
        m.screws('jaw', f'block {i + 1}', [Ring('y', at=(x + sx * P.BLK_HOLE[0], zc + sz * P.BLK_HOLE[1]), on=ya, r=(1.72, 3.0)) for sx in (1, -1) for sz in (1, -1)])
        for s in (1, -1):
            m.spring(Rect('z', on=zc + s * 4.6, x=(x - 9.4, x + 9.4), y=(ya + 4, ya + 7)), (0, K_BLOCK / 2, K_BLOCK / 2), name=f'balls {i + 1}{s:+d}')
    xp = -o / 2
    mesh = Rect('y', on=y0, x=(max(x0 + .3, xp - 3), min(x1 - .3, xp + 3)), z=(z0 + .5, z1 - .5))
    m.spring(mesh, (2e5, 0, 0), name='pinion')
    seat = Rect('z', on=P.SEAT_Z, x=(P.SEAT_X0 + .4, P.GROOVE_X - 3.3), y=(-P.SEAT_Y + .4, P.SEAT_Y - .4))
    tip = (0, 0, P.TIP_Z)
    m.remote(seat, point=(0, 0, P.TIP_Z - 5), F=(100, 0, 0), case='grip 100 N', name='pad')
    m.remote(mesh, point=(xp, P.RACK_Y, (z0 + z1) / 2), F=(0, 36.4, 0), case='grip 100 N', name='teeth push apart')
    m.remote(seat, point=tip, F=(0, 100, 0), case='side 100 N, to the rail', name='tip')
    m.remote(seat, point=tip, F=(0, -100, 0), case='side 100 N, to the middle', name='tip')
    m.remote(seat, point=tip, F=(0, 0, -100), case='push 100 N on the tip', name='tip')
    m.combine('grip 120 + side 50 N', **{'grip 100 N': 1.2, 'side 100 N, to the rail': .5})
    r = m.run(size=size, meshes=meshes, max_dof=max_dof)
    n = name or f'fem_jaw_{o:g}'
    r.save(n, folder=OUT)
    d = json.load(open(os.path.join(OUT, n + '.json')))
    for c, v in d['cases'].items():
        print('CASE', c, 'moves', {a: q.get('moves_mm') for a, q in v['stiffness'].items()})
        for z in ('free', 'support', 'corner'):
            q = v['used'].get('von Mises', {}).get(z)
            if q:
                print('   ', z, [(w['body'], round(w['MPa'], 1), [round(x, 1) for x in w['at']]) for w in q[:5]])
    if pic:
        print(r.picture(folder=OUT))
    return r


if __name__ == '__main__':
    a = [float(x) for x in sys.argv[1:] if x.replace('.', '').isdigit()]
    run(*a[:1], max_dof=int(a[1]) if len(a) > 1 else 260000, meshes=1 if 'quick' in sys.argv else 2, pic='pic' in sys.argv)
