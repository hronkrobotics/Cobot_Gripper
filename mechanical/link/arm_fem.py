"""Strength and give of the moving parts of OLGA Link, owner DRIVE. Calculated, not tested. Uses simulation/fea.

    python arm_fem.py inner [opening] [held]       inner arm with lever plate, steel sleeves and pins
    python arm_fem.py outer [opening] [held]       outer arm with its two pins
    python arm_fem.py knuckle [opening] [held]     finger seat with its two pins

Cases: grip = both fingers press (100 N short, 70 N held). side = 50 N along y at the fingertip, half of it on each arm.
Forces come from statics (fem_body.finger). Everything is in the frame of the arm: x outward, y front, z along the link, origin in the lower pivot.
The bearings hold the pins round about and let them turn and tilt. Lever plate and arm only touch, the three sleeves join them.
Sleeves, pins and rings are as big as their holes in the arm: the thin epoxy round them counts as metal.
Give of the fingertip = movement at the eyes + movement of the roller x ratio of the lever."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '../../simulation/fea'), os.path.join(HERE, '../common'), os.path.join(HERE, '../cadkit')]
import numpy as np                                                     # noqa: E402
import params as P                                                     # noqa: E402
import helpers as H                                                    # noqa: E402
import fem_body as FB                                                  # noqa: E402
from fea import Box, Cyl, Model, Plane                                 # noqa: E402

SHOTS = os.path.join(HERE, 'shots')
TIP = P.H_SEAT + 62.0
AL = dict(E=71700.0, yield_=480.0, allow=330.0)                        # 7075-T6: handbook values, allowed = 0.69 x yield (short loads)
PIN = dict(E=205000.0, yield_=1000.0, allow=600.0)                     # hardened dowel pin, allowed value is our choice
SLEEVE = dict(E=205000.0, yield_=235.0, allow=160.0)
K = 20000.0
NEAR = {'shelf corner, 1 mm inside': (6.9, -13.9, 61.6), 'shelf corner, 2 mm inside': (6.2, -14.4, 62.3), 'shelf corner, 3 mm inside': (5.5, -15.0, 63.0), 'upper corner, 1 mm inside': (6.8, -14.2, 66.0)}      # points in the inner arm


def forces(o, F):
    """forces on the parts of the right finger in the frame of the arm, (x, z): on the inner arm at tip, roller, spring; on the outer arm at tip, spring"""
    th = P.theta(o)
    fa, fb, q, _ = FB.finger(o, 1, (F, 0.0))                            # arm on shell, arm on shell, roller on cam
    u, v = (np.array(k) for k in P.dirs(th))
    a, b, ln = P.spring_line(th)
    s = P.spring_force(th) * (a * u + b * v) / ln
    turn = lambda f: (float(f @ u), float(f @ v))
    fa, fb, q = np.array(fa), np.array(fb), np.array(q)
    return dict(tip1=turn(fa + q - s), roll=turn(-q), spr=turn(s), tip2=turn(fb + s), th=th, lean=a / ln)


BAND = 3.9


def cyl(d, y0, y1, x=0.0, z=0.0, band=None):
    from build123d import Cylinder, Location
    q = lambda r, a, b: Location((x, (a + b) / 2, z), (90, 0, 0)) * Cylinder(r, b - a)
    if not band:
        return q(d / 2, y0, y1)
    a, b = band                                                          # a hair thinner where the bearing sits, so that the program finds this piece
    return q(d / 2, y0, a) + q(BAND, a, b) + q(d / 2, b, y1)


def pivots(m, front, rear):
    """the two 688 bearings: round about, the pins can tilt in them. A bearing gives no turning moment: only the front one is stopped from turning, and there the moment is zero because the forces are in balance"""
    m.cylinder(Cyl('y', at=(0, 0), r=BAND, span=(31.3, 32.9)).of(front), radial=True, axial=True, turning=True, name='bearing 688, front')
    m.cylinder(Cyl('y', at=(0, 0), r=BAND, span=(-32.9, -31.3)).of(rear), radial=True, axial=False, turning=False, name='bearing 688, rear')


def rings(m):
    """outer rings of the two tip bearings, bonded: they spread the force in the eye"""
    from build123d import Cylinder, Location
    for s, n in ((1, 'front'), (-1, 'rear')):
        q = Location((0, s * (P.TIP_IN + 17.6) / 2, P.R), (90, 0, 0)) * (Cylinder(P.TIP_D / 2, 17.6 - P.TIP_IN) - Cylinder(5.5, 17.6 - P.TIP_IN))
        m.add('Ring ' + n, q, 'steel', **PIN)
    m.eye = {n: Cyl('y', at=(0, P.R), r=5.5).of('Ring ' + n) for n in ('front', 'rear')}


def seats(m, f, case):
    """force f, half on each tip bearing"""
    for n, q in m.eye.items():
        m.bearing(q, (f[0] / 2, 0, f[1] / 2), case=case, name=f'{case}, tip bearing {n}')
        if case == 'grip':
            m.probe_face('eye ' + n, q)


def side(m, o, F):
    """half of a push along y at the fingertip"""
    th = math.radians(P.theta(o))
    pt = (-TIP * math.sin(th), 0, P.R + TIP * math.cos(th))
    m.remote(m.eye['front'] | m.eye['rear'], point=pt, F=(0, F / 2, 0), case='side', name='side push')


def inner(o=70.0, load='short', grip=100.0, push=50.0, name=None, **run):
    from build123d import Plane as BP, Polygon, extrude
    from shapes2d import hexagon
    f = forces(o, grip)
    m = Model(f'Inner arm of OLGA Link, opening {o:g} mm, {load}')
    m.add('Arm', 'link/parts_arm.py:Inner Arm Right', 'petcf', layers='x', load=load, holes=0)
    m.add('Lever Plate', 'link/parts_drive.py:Lever Plate Right', '6061', holes=2.6, **AL)
    y0, y1 = P.LEV_Y
    for i, z in enumerate(P.LEV_S):
        pts = [q[1] for q in hexagon(P.LEV_X, z, P.SLEEVE_AF, 30)[:6]]
        s = extrude(BP(origin=(0, y0 - 8.05, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0)) * Polygon(*[(x, -q) for x, q in pts], align=None), 8.05, dir=(0, 1, 0))
        m.add(f'Sleeve {i + 1}', s, 'steel', **SLEEVE)
    m.add('Front Pin', cyl(8.0, y0, 34.6, band=(31.3, 32.9)), 'steel', **PIN)
    m.add('Rear Pin', cyl(P.PIN_D, -34.4, -10.7, band=(-32.9, -31.3)), 'steel', **PIN)
    e = H.lever_end()
    m.add('Roller Pin', cyl(5.0, 18.1, y1, *e), 'steel', **PIN)
    m.loose('Arm', 'Lever Plate')
    pivots(m, 'Front Pin', 'Rear Pin')
    rings(m)
    for w, case in ((f, 'grip'), (forces(o, 0.0), 'spring only')):         # spring only: the motor holds the arm, nothing between the fingers
        seats(m, w['tip1'], case)
        m.remote(Cyl('y', at=e, r=2.5, span=(18.2, 22.2)).of('Roller Pin'), point=(e[0], P.ROLL_Y, e[1]), F=(w['roll'][0], 0, w['roll'][1]), case=case, name=case + ', roller')
        m.remote(Cyl('y', at=(P.CROWN_IN, P.SPR_IN[1] + P.CROWN), r=P.CROWN, span=(-13, 13)).of('Arm'), point=(P.CROWN_IN - P.CROWN * f['lean'], 0, P.SPR_IN[1]), F=(w['spr'][0], 0, w['spr'][1]), case=case, name=case + ', spring')
    side(m, o, push)
    m.probe_face('roller', Cyl('y', at=e, r=2.5, span=(18.2, 22.2)).of('Roller Pin'))
    for nm, pt, b in (('front pin, bearing', (0, 32, 0), 'Front Pin'), ('front pin, plate', (0, 25, 0), 'Front Pin'), ('rear pin, bearing', (0, -32, 0), 'Rear Pin'), ('rear pin, end inside', (0, -11, 0), 'Rear Pin'), ('roller pin in the plate', (e[0], 25.2, e[1]), 'Roller Pin'),
                      ('plate, first screw', (4.8, 25.2, P.LEV_S[0]), 'Lever Plate'), ('plate, last screw', (4.4, 25.2, P.LEV_S[2]), 'Lever Plate'), ('arm, back front', (-8.9, 20.0, 40.0), 'Arm'), ('arm, back rear', (-8.9, -26.0, 40.0), 'Arm'), ('arm, back rear low', (-8.9, -26.0, 14.0), 'Arm')):
        m.probe(nm, pt, body=b)
    for nm, pt in NEAR.items():
        m.probe(nm, pt, body='Arm')
    r = finish(m, name or f'fem_inner_{o:g}{"_held" if load == "held" else ""}', **run)
    q = r.data
    def tip(case, w):
        """x of the front and the rear eye with the roller back on its groove (the whole arm turns by what the lever gives), mm"""
        a, b, g = (q['cases'][case]['probes'][k]['u_mm'] for k in ('eye front', 'eye rear', 'roller'))
        n = np.array(w['roll']) / np.hypot(*w['roll'])
        turn = (g[0] * n[0] + g[2] * n[1]) / (e[1] * n[0] - e[0] * n[1])
        return a[0] - turn * P.R, b[0] - turn * P.R
    full, rest = tip('grip', f), tip('spring only', forces(o, 0.0))
    k = 50.0 / grip * math.cos(math.radians(f['th']))
    u, v = ((x - y) * k for x, y in zip(full, rest))
    z = math.cos(math.radians(f['th']))
    print(f'== opening {o:g}, {grip:g} N: 50 N more at the fingertip gives {u:.3f} front, {v:.3f} rear, difference {u - v:.3f} mm. The spring alone: {rest[0] * z:.3f} front, {rest[1] * z:.3f} rear, difference {(rest[0] - rest[1]) * z:.3f}')
    for nm in NEAR:                                                         # the corner itself has no true value in this method, 1 to 3 mm beside it there is one
        t = q['cases']['grip']['probes'][nm]['stress_MPa']
        print(f'   {nm}: pull across the layers {t["xx"]:.1f}, shear between layers {math.hypot(t["xy"], t["zx"]):.1f}, along the layers {t["yy"]:.1f} and {t["zz"]:.1f} MPa')
    s = r.data['cases']['side'] if 'cases' in q else q
    print('   side push', push, 'N: eyes move y', *(round(s['probes'][k]['u_mm'][1], 3) for k in ('eye front', 'eye rear')), 'turn', s['probes']['eye front']['turn_deg'])
    return r


def outer(o=70.0, load='short', grip=100.0, push=50.0, name=None, **run):
    f = forces(o, grip)
    m = Model(f'Outer arm of OLGA Link, opening {o:g} mm, {load}')
    m.add('Arm', 'link/parts_arm.py:Outer Arm Right', 'petcf', layers='x', load=load)
    m.add('Front Pin', cyl(P.PIN_D, 10.45, 34.5, band=(31.3, 32.9)), 'steel', **PIN)
    m.add('Rear Pin', cyl(P.PIN_D, -34.5, -10.45, band=(-32.9, -31.3)), 'steel', **PIN)
    pivots(m, 'Front Pin', 'Rear Pin')
    rings(m)
    seats(m, f['tip2'], 'grip')
    a = f['spr']
    m.remote(Cyl('y', at=(P.CROWN_OUT, P.SPR_OUT[1] - P.CROWN), r=P.CROWN, span=(-13, 13)).of('Arm'), point=(P.CROWN_OUT + P.CROWN * f['lean'], 0, P.SPR_OUT[1]), F=(-a[0], 0, -a[1]), case='grip', name='spring')
    side(m, o, push)
    return finish(m, name or f'fem_outer_{o:g}{"_held" if load == "held" else ""}', **run)


def knuckle(o=70.0, load='short', grip=100.0, push=50.0, name=None, **run):
    th = P.theta(o)
    m = Model(f'Knuckle Seat of OLGA Link, opening {o:g} mm, {load}')
    m.add('Knuckle', 'link/parts_arm.py:Knuckle Seat', 'petcf', layers='y', load=load)
    c = (P.T_PAD, -P.H_SEAT)
    d = (c[0] + P.OFF[0], c[1] + P.OFF[1])
    for n, (x, z) in (('Pin 1', c), ('Pin 2', d)):
        m.add(n, cyl(5.04, -18, 18, x, z), 'steel', **PIN)
        for s in (1, -1):
            m.spring(Cyl('y', at=(x, z), r=2.52, span=sorted((s * 13.6, s * 17.6))).of(n), (K, K, K), name=f'bearing 695, {n} {"front" if s > 0 else "rear"}')
    top = Plane(z=0.0).of('Knuckle')
    m.remote(top, point=(0, 0, 31.0), F=(grip, 0, 0), case='grip', name='pad')
    m.remote(top, point=(0, 0, 62.0), F=(grip, 0, 0), case='tip', name='fingertip')
    m.remote(top, point=(0, 0, 62.0), F=(0, push, 0), case='side', name='side push')
    return finish(m, name or f'fem_knuckle_{o:g}{"_held" if load == "held" else ""}', **run)


def finish(m, n, **run):
    r = m.run(**(dict(size=4.0, smallest=1.2, curvature=6, meshes=2, finer=0.8, max_dof=300000) | run))
    r.show()
    r.save(n, folder=SHOTS)
    print(r.picture(n, folder=SHOTS))
    return r


if __name__ == '__main__':
    a = sys.argv[1:] or ['inner']
    o = [float(x) for x in a[1:] if x.replace('.', '').isdigit()][:1] or [70.0]
    k = dict(load='held', grip=70.0, push=20.0) if 'held' in a else {}
    if 'fast' in a:
        k |= dict(meshes=1, size=5.0, smallest=1.6)
    globals()[a[0]](o[0], **k)
