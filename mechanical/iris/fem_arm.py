"""Strength and give of one arm of OLGA Iris, with its sector, the steel core of the pivot and the steel core of the finger. Calculated, not tested. Uses dev/simulation/fea.

    python fem_arm.py [opening] [max unknowns] [held]
    python fem_arm.py [opening] [max unknowns] socket      the finger core only presses on the two sides of its socket that it leans on, its screw does nothing: the worst case for the socket
Frame: the pivot is the Z axis, the middle of the hand lies at x = +45. So the pinion touches the sector at x = 31.5 and holds it along y.
The two bearings are stiff here (calc.py adds what they give). The arm, the inner ring of the upper bearing and the sector are bonded where the two M6 clamp them.
The finger core is bonded in its socket, except with "socket".
Teeth outside the mesh are left away. Not in it: play, spring legs. Results: shots/fem_arm_*.json"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '../../dev/simulation/fea'), os.path.join(HERE, '../common'), os.path.join(HERE, '../cadkit')]
import params as D                                                     # noqa: E402
OUT = os.path.join(HERE, 'shots')
TAN = math.tan(math.radians(20))


def cyl(r, z0, z1, x=0.0, y=0.0):
    from build123d import Cylinder, Pos
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(r, z1 - z0)


def cone(r0, r1, z0, z1, x=0.0, y=0.0):
    from build123d import Cone, Pos
    return Pos(x, y, (z0 + z1) / 2) * Cone(r0, r1, z1 - z0)


def hexa(af, z0, z1, x=0.0, y=0.0, turn=0.0):
    from build123d import Polygon, Pos, extrude
    r = af / 2 / math.cos(math.radians(30))
    return Pos(x, y, z0) * extrude(Polygon(*[(r * math.cos(math.radians(turn + 60 * i)), r * math.sin(math.radians(turn + 60 * i))) for i in range(6)], align=None), z1 - z0)


def solid(s):
    return max(s.solids(), key=lambda q: q.volume)


def run(o=80.0, max_dof=130000, load='short', size=3.2, socket=False):
    from asm import Asm
    from fea import Box, Cyl, Model, Plane
    A, ph = Asm('iris'), D.phi(o)
    m6 = D.M6
    rh, rs = m6['head'] / 2, m6['d'] / 2                               # the cone of the hole, so that the steel head lies on it
    k = rh - rs
    c, s = math.cos(math.radians(ph)), math.sin(math.radians(ph))
    FR = ((0, 0, 0), (c, s, 0), (-s, c, 0), (0, 0, 1))                 # the arm stands at its opening angle
    m = Model(f'Arm of OLGA Iris, opening {o:g} mm, {load}')
    sec = A.shape('Sector')
    t = math.radians(-ph)                                              # the pinion touches here, arm frame
    keep = solid(extr([(0, 0), (40 * math.cos(t - .13), 40 * math.sin(t - .13)), (40 * math.cos(t + .13), 40 * math.sin(t + .13))], 70, 95))
    sec = solid(sec - (cyl(36, 70, 95) - cyl(29.3, 70, 95) - keep))
    m.add('Arm', solid(A.shape('Arm')), 'petcf', layers='z', load=load, frame=FR)
    m.add('Sector', sec, 'petcf', layers='z', load=load, frame=FR)
    zt, zb = D.ARM_Z[1] - m6['sink'], D.SLEEVE_Z + m6['sink']
    core = hexa(D.CORE['af'] - .2, D.PIVOT_Z, D.PIVOT_Z + D.CORE['l']) + cyl(rs - .3, D.PIVOT_Z + D.CORE['l'] - 1, zt - k + .01) + cone(rs, rh, zt - k, zt) + cyl(rs - .3, zb + k - .01, D.PIVOT_Z + 1) + cone(rh, rs, zb, zb + k)
    STEEL = dict(E=205000.0, yield_=640.0, allow=300.0)
    m.add('Core', solid(core), 'steel', frame=FR, **STEEL)
    z0, z1 = D.TOP_BRG
    mid = (z0 + z1) / 2
    m.add('Ring', solid(cyl(14.5, z0, z1) + cyl(14.6, mid - 1.5, mid + 1.5) - cyl(D.NECK[1] + .025, z0 - 1, z1 + 1)), 'steel', **STEEL)
    zf = D.ARM_Z[0] + m6['sink']
    fin = hexa(D.CORE['af'] + D.CORE['play'], D.CORE_Z, D.CORE_Z + D.CORE['l'], D.L, 0, D.CORE_TURN) + cyl(rs - .3, zf + k - .01, D.CORE_Z + 1, D.L) + cone(rh, rs, zf, zf + k, D.L)
    if socket:
        fin = hexa(D.CORE['af'], D.CORE_Z + .05, D.CORE_Z + D.CORE['l'], D.L, 0, D.CORE_TURN)
    m.add('Finger', solid(fin), 'steel', frame=FR, **STEEL)
    m.tie(Cyl('z', at=(0, 0), r=D.NECK[1]).of('Arm'), Cyl('z', at=(0, 0), r=D.NECK[1] + .025).of('Ring'), gap=.06, name='neck in the inner ring')
    m.cylinder(Cyl('z', at=(0, 0), r=14.6).of('Ring'), radial=True, axial=True, turning=False, name='upper bearing')
    m.cylinder(Cyl('z', at=(0, 0), r=D.SHAFT[1], span=D.LOW_BRG).of('Sector'), radial=True, axial=False, turning=False, name='lower bearing')
    zm = (D.SEC_Z[0], min(D.SEC_Z[1], D.PIN_Z[1]))
    teeth = Box(x=(29.9, 34.0), y=(-3.6, 3.6), z=(zm[0] - .1, zm[1])).of('Sector')
    m.spring(teeth, (0, 3e5, 0), name='pinion')
    tip, pad = (D.L * c, D.L * s, D.TIP_Z), (D.L * c, D.L * s, D.TIP_Z - 5)
    u = (pad[0] - D.R, pad[1])
    n = math.hypot(*u) or 1.0
    u = (u[0] / n, u[1] / n)                                           # a gripped part pushes the finger away from the middle
    top = Box(z=(D.ARM_Z[1] + 15, None)).of('Finger')
    F = 100.0
    if socket:                                                         # the flats it leans on: toward the force in the upper half of the socket, away from it in the lower half
        zm0 = (D.CORE_Z + D.ARM_Z[1]) / 2
        au = math.degrees(math.atan2(u[1], u[0]))
        for i in range(6):
            a = ph + D.CORE_TURN + 30 + 60 * i
            w = abs((a - au + 180) % 360 - 180)
            if 45 < w < 135:
                continue
            nx, ny = math.cos(math.radians(a)), math.sin(math.radians(a))
            at = lambda h: (D.L * c + nx * h, D.L * s + ny * h, 0)
            z = (zm0, D.ARM_Z[1]) if w < 90 else (D.CORE_Z, zm0)
            q = Box(z=z)
            m.tie(Plane(normal=(nx, ny, 0), at=at(D.CORE['af'] / 2)).of('Finger') & q, Plane(normal=(-nx, -ny, 0), at=at((D.CORE['af'] + D.CORE['play']) / 2)).of('Arm') & q, gap=.08, name=f'socket, side {a % 360:.0f} deg')
    lever = pad[0] * u[1] - pad[1] * u[0]
    Ft = F * lever / D.RS
    m.remote(top, point=pad, F=(F * u[0], F * u[1], 0), case='grip 100 N', name='pad')
    m.remote(teeth, point=(D.RS, 0, sum(zm) / 2), F=(-abs(Ft) * TAN, 0, 0), case='grip 100 N', name='teeth push apart')
    m.remote(top, point=tip, F=(0, 0, -F), case='push 100 N on the tip', name='tip')
    m.remote(top, point=tip, F=(0, 0, F), case='pull 100 N at the tip', name='tip')
    m.probe_face('finger', top)
    m.probe_face('teeth', teeth)
    for q, a in (('arm beside the hub, upper side', (19.5, 0, D.ARM_Z[1] - 1)), ('arm beside the socket', (D.L - 7.0, 0, D.ARM_Z[1] - 1)), ('root of the neck', (D.NECK[1] - 1, 0, D.TOP_BRG[1] - .5))):
        m.probe(q, (a[0] * c - a[1] * s, a[0] * s + a[1] * c, a[2]), body='Arm')
    r = m.run(size=size, meshes=2, finer=.8, max_dof=max_dof, smallest=1.0)
    n = f'fem_arm_{o:g}' + ('_held' if load == 'held' else '') + ('_socket' if socket else '')
    r.save(n, folder=OUT)
    d = json.load(open(os.path.join(OUT, n + '.json'), encoding='utf8'))
    print(f'== opening {o:g}: arm angle {ph:.1f}, force direction {math.degrees(math.atan2(u[1], u[0])):.0f} deg, lever {lever:.1f} mm, tooth force {Ft:.0f} N')
    for case, v in d['cases'].items():
        q = v['probes']
        mv = q['finger']['u_mm']
        print('CASE', case, '| finger area moves', [round(x, 3) for x in mv], 'turns', q['finger'].get('turn_deg'), '| along the grip', round(mv[0] * u[0] + mv[1] * u[1], 3))
        for kind, z in v['used'].items():
            for place in ('free', 'support', 'corner'):
                w = z.get(place)
                if w:
                    print('   ', kind, place, [(e['body'], round(e['MPa'], 1), [round(x, 1) for x in e['at']]) for e in w[:3]])
    return r


def extr(pts, z0, z1):
    from build123d import Polygon, Pos, extrude
    return Pos(0, 0, z0) * extrude(Polygon(*pts, align=None), z1 - z0)


if __name__ == '__main__':
    a = [float(x) for x in sys.argv[1:] if x.replace('.', '').isdigit()]
    run(*a[:1] or [80.0], **(dict(max_dof=int(a[1])) if len(a) > 1 else {}), load='held' if 'held' in sys.argv else 'short', socket='socket' in sys.argv)
