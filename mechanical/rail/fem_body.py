"""Strength and stiffness of the body of OLGA Rail, owner RAIL BODY. Calculated, not tested. Uses simulation/fea.

    python fem_body.py side 140            side push and grip at 140 mm opening, both shells with their screws, rails, motor plate
    python fem_body.py crash               7 N m of the motor against the stops in the end walls
Model: both real shells (letters and holes under 3.5 mm left out). The two rails are steel bars glued to their grooves (the screws are tight). The motor plate touches the
shells only at its four screws. The shells touch each other at y = 0 but hold together only round the four long screws (no contact elsewhere, so it is softer than the real one).
Supports: the holes of the four Foot Strips (aluminium, glued into the shells), and the front ledge on the robot plate. Results go to shots/fem_*.json and .png
free = away from edges and supports, there the numbers are good. corner = at a sharp inner edge, support = where the model is held: these grow with a finer mesh, they are no true
stresses. The two weak spots, foot screws and stop walls, have their own fine models in fem_local.py.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '../../simulation/fea'), os.path.join(HERE, '../common'), os.path.join(HERE, '../cadkit')]
import params as D                                                     # noqa: E402
import params_body as P                                                # noqa: E402

TIP = D.TIP_Z
PROBES = [(f'x {x} z {z}', (x, P.YO, z), 'Front Shell') for x, zs in ((0, (5, 40, 72, 84, 95, 105)), (40, (72, 84, 95, 105)), (70, (76, 84, 95, 104))) for z in zs] + [
    (f'foot {x} {y} {z}', (x, y, z), 'Front Shell' if y > 0 else 'Back Shell') for x, y, z in ((0, P.YO, 20), (30, P.YO, 20), (0, 27, 8.2), (30, 27, 8.2), (40, 12, 10), (40, -12, 10), (40, 12, 30), (40, -12, 30), (40, 28, 40), (40, -28, 40), (0, -P.YO, 20), (-40, -12, 10))] + [
    (f'rail x {x} z {z}', (x, D.RAIL_FRONT, z), 'rail right') for x in (15, 55, 74) for z in (91.2, 99.6)]
OUT = os.path.join(HERE, 'shots')


def model(title, load='short', seam='loose'):
    from fea import Model, Cyl, Plane, Rect, Ring, Box                 # noqa: F401
    from build123d import Box as B3, Cylinder, Pos, Rot
    import olga_shared as S
    bx = lambda x0, x1, y0, y1, z0, z1: Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * B3(x1 - x0, y1 - y0, z1 - z0)
    m = Model(title)
    for n in ('Front Shell', 'Back Shell'):
        m.add(n, 'rail/parts_body.py:' + n, 'petcf', layers='y', load=load, holes=4.9, params={'params_body.WORD_H': 0, 'olga_shared.STRIP.gap': 0.0, 'olga_shared.STRIP.glue': 0.0})
    k, z = S.STRIP, S.SIDE_Z + S.SIDE_UP
    for s in (1, -1):
        for y in S.SIDE_Y:
            a, b = sorted((0, math.copysign(abs(y) + k['l'] / 2, y)))
            m.add(f'strip {s:+d} {y:+g}', bx(*sorted((s * (S.FOOT_X - k['t']), s * S.FOOT_X)), a, b, z - k['h'] / 2, z + k['h'] / 2) - Pos(s * 38, y, z) * Rot(0, 90, 0) * Cylinder(S.SIDE_D / 2, 9), '6061')
    for s, n in ((1, 'rail right'), (-1, 'rail left')):
        y = sorted((s * D.RAIL_FRONT, s * D.RAIL_Y))
        m.add(n, bx(-75, 75, *y, D.RAIL_Z - 4.5, D.RAIL_Z + 4.5), 'steel')
    z1 = P.FLOOR_Z
    plate = bx(-30, 30, -28.7, 28.7, z1 - D.MP_T, z1 - .1) - Pos(0, 0, 70) * Cylinder(19.3, 20)
    for x, y in D.MP_SCREWS:
        e = D.MP_EAR[1] - D.MP_SCREW[1]
        plate += bx(x - 3.5, x + 3.5, *sorted((math.copysign(20, y), y + math.copysign(e, y))), z1 - D.MP_T, z1 - .1) + bx(x - 3.5, x + 3.5, *sorted((math.copysign(24.0, y), y + math.copysign(e, y))), z1 - .2, z1)
    m.add('motor plate', plate.solids()[0], '6061')
    if seam == 'loose':
        m.loose('Front Shell', 'Back Shell')
        m.screws('Front Shell', 'Back Shell', [Ring('y', at=(s * x, z), on=0, r=(2.1, 3.9)) for x, z in P.COLS for s in (1, -1)] + [Ring('y', at=(s * x, z), on=0, r=(.6, 3.6)) for x, z in P.PINS for s in (1, -1)])
    for s in (1, -1):
        for y in S.SIDE_Y:
            m.cylinder(Cyl('x', at=(y, S.SIDE_Z + S.SIDE_UP), r=S.SIDE_D / 2, span=sorted((s * 37.0, s * 40.0))).of(f'strip {s:+d} {y:+g}'), radial=True, axial=True, name=f'M4 y {y:g} ' + ('right' if s > 0 else 'left'))
    m.slide(Rect('z', on=S.LEDGE_Z, x=(-33, 33), y=(25.5, 28.9)), name='front ledge on the robot plate')
    return m


def patches(s, o):
    """steel part of the two blocks of one jaw on its rail, s = 1 right, -1 left"""
    from fea import Rect
    q = None
    for x in D.BLK_X:
        c = s * (x + o / 2)
        r = Rect('y', on=s * D.RAIL_FRONT, x=(c - 9.4, c + 9.4), z=(D.RAIL_Z - 4.3, D.RAIL_Z + 4.3))
        q = r if q is None else q | r
    return q


def side(o=140.0, load='short', name=None, seam='loose', **run):
    m = model(f'OLGA Rail body, opening {o:g}', load, seam)
    for n, q, b in PROBES:
        m.probe(n, q, b)
    m.remote(patches(1, o), point=(o / 2 + 5, 0, TIP), F=(0, 50, 0), case='50 N sideways', name='tip right')
    for s in (1, -1):
        m.remote(patches(s, o), point=(s * o / 2, 0, TIP - 10), F=(s * 100, 0, 0), case='grip 100 N', name='pad ' + ('right' if s > 0 else 'left'))
        m.remote(patches(s, o), point=(s * o / 2, s * 12, D.SPR_Z - 11.95), F=(-s * 100, 0, 0), case='grip 100 N', name='rack ' + ('right' if s > 0 else 'left'))
    m.combine('both', **{'50 N sideways': 1, 'grip 100 N': 1})
    m.combine('100 N sideways', **{'50 N sideways': 2})
    return go(m, name or f'fem_side_{o:g}' + ('_held' if load == 'held' else '') + ('_glue' if seam == 'glue' else ''), **run)


def crash(name='fem_crash', **run):
    """motor torque and stops. 292 N is 7 N m on the pitch radius, 680 and 450 N is the hit at full speed (crash_open, crash_closed in calc.py)"""
    from fea import Cyl, Rect
    m = model('OLGA Rail body, motor torque and end stops')
    y, z = D.STOP_OPEN['y'], D.STOP_OPEN['z']
    pocket = lambda s: Rect('x', on=s * P.STOP['x'], y=sorted((s * y[0], s * y[1])), z=z)
    m.remote(Cyl('z', at=(0, 0), r=19.3), point=(0, 0, 72), M=(0, 0, 7000), case='motor 7 Nm against the open stops', name='motor')
    y1, z1 = D.STOP_CLOSED['y'], D.STOP_CLOSED['z']
    A, B = 'motor 7 Nm against the open stops', 'motor 7 Nm against the closed stops'
    m.remote(Cyl('z', at=(0, 0), r=19.3), point=(0, 0, 72), M=(0, 0, -7000), case=B, name='motor')
    F = 7000 / 24                                                                                 # push of the gear on every rack, 12 from the middle. The stop stands further out, the blocks take the difference on the rail
    for s in (1, -1):
        m.remote(pocket(s), point=(s * P.STOP['x'], s * sum(y) / 2, sum(z) / 2), F=(s * F, 0, 0), case=A, name='stop')
        m.remote(patches(s, 140), point=(s * 34, s * 25, D.RAIL_Z), M=(0, 0, F * 5.4), case=A, name='blocks')
        m.force(Rect('x', on=-s * (P.XI - D.END_PAD), y=sorted((s * y1[0], s * y1[1])), z=z1), (-s * F, 0, 0), case=B, name='stop')
        m.remote(patches(s, 0), point=(-s * 36, s * 25, D.RAIL_Z), M=(0, 0, -F * 5.9), case=B, name='blocks')
    for s in (1, -1):                                                                             # the gear makes both jaws hit at the same time
        m.remote(pocket(s), point=(s * P.STOP['x'], s * sum(y) / 2, sum(z) / 2), F=(s * 680, 0, 0), case='both jaws hit the open stops, 680 N each', name='stop')
        m.force(Rect('x', on=-s * P.XI, y=sorted((s * y1[0], s * y1[1])), z=z1), (-s * 450, 0, 0), case='both jaws hit the closed stops, 450 N each', name='stop')
    m.force(Rect('z', on=P.TOP_Z, x=(-10, 10), y=(14.6, 22.6)), (0, 0, -50), case='thumb 50 N on the edge of the lip', name='lip')
    return go(m, name, **run)


def go(m, n, size=3.0, meshes=1, max_dof=420000, **k):
    r = m.run(size=size, meshes=meshes, max_dof=max_dof, **k)
    r.save(n, folder=OUT)
    d = json.load(open(os.path.join(OUT, n + '.json')))
    for c, v in d['cases'].items():
        print('CASE', c, 'moves', {a: q.get('moves_mm') for a, q in v['stiffness'].items()})
        print('    probes, movement in y:', {a: round(q['u_mm'][1], 3) for a, q in v.get('probes', {}).items()})
        print('    foot, up and down:', {a[5:]: round(q['u_mm'][2], 3) for a, q in v.get('probes', {}).items() if a[:4] == 'foot'})
        for f in ('along layers', 'across layers', 'von Mises'):
            if f in v['used']:
                for z in ('free', 'support', 'corner'):
                    q = v['used'][f].get(z)
                    if q:
                        print('   ', f, z, [(w['body'], round(w['MPa'], 1), [round(x) for x in w['at']]) for w in q[:5]])
    return r


if __name__ == '__main__':
    a = sys.argv[1:] or ['side', '140']
    num = [float(x) for x in a[1:] if x.replace('.', '').isdigit()]
    if a[0] == 'side':
        r = side(*num[:1], load='held' if 'held' in a else 'short', seam='glue' if 'glue' in a else 'loose', size=num[1] if len(num) > 1 else 3.0)
    else:
        r = crash(size=num[0] if num else 3.0)
    if 'pic' in a:
        print(r.picture(folder=OUT))
