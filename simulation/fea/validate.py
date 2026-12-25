"""Checks the solver against formulas and published values. Every reference names its source.

    python validate.py                 all cases (about 2 minutes on a busy computer), writes results/validation.json and validation.png
    python validate.py beam hole       only these; the other rows of validation.json stay
Cases: beam hole pin ring plate patch layers extras shaft bars turned traps cad
"""
import json
import math
import os
import sys

from fea import *                                                    # noqa: F401,F403
from fea import OUT
from build123d import Solid, Plane as WP, Location

ROWS = []
BEAM = 'Euler-Bernoulli beam plus Timoshenko shear, factor 5/6 (any strength of materials book)'
NASA = 'NASA TP-3192 (Shivakumar and Newman 1992), equations 5 to 7 with Tables 3 and 4: 3D finite elements, fit within 1 %. ntrs.nasa.gov/citations/19920016754'
HEY = 'Heywood fit 2 + (1 - d/W)^3 on the net section, within 2 % of Howland (Peterson handbook chart), thin plate'
WIN = 'Winkler-Bach curved beam theory (Timoshenko, Strength of Materials; same case as Roark, circular rings, case 1)'
GOL = 'exact plane solution for a curved bar with an end force (Golovin; Timoshenko and Goodier, Theory of Elasticity, bending of a curved bar by a force at the end)'
KIR = 'Kirchhoff plate, clamped edge, plus Mindlin shear term (Timoshenko, Theory of Plates and Shells)'
LAME = 'Lame thick cylinder, plane stress (exact)'
EXACT = 'exact: any linear field must come out without error (curved elements: a very small error from the four point rule is normal)'
TOR = 'Saint-Venant torsion of a round bar (exact)'
BEN = 'bending stress M z / I and movement M L^2 / 2 E I (any strength of materials book)'
CYL = 'plate bent to a cylinder (Timoshenko, Theory of Plates and Shells), plus shear, factor 5/6'
LAM = 'bending of a beam from two materials, transformed section (any strength of materials book)'
OFF = 'off-axis stiffness of a transversely isotropic bar (Lekhnitskii; Jones, Mechanics of Composite Materials)'


def row(group, case, ours, ref, unit, source, limit=2.0):
    d = 100 * (ours - ref) / ref if ref else 0.0
    ROWS.append(dict(group=group, case=case, ours=float(f'{float(ours):.5g}'), reference=float(f'{ref:.5g}'), unit=unit, diff_percent=round(d, 2), limit_percent=limit, ok=bool(abs(d) <= limit), source=source))
    print(f"   {'ok ' if abs(d) <= limit else 'BAD'} {case:58s} {ours:10.5g} {ref:10.5g} {unit:7s} {d:+6.2f} %")


def mat(E, nu=0.3, allow=100.0, rho=2.7, **k):
    return dict(name=f'test material E {E:g}', rho=rho, E=E, nu=nu, allow=allow, **k)


def box(x0, y0, z0, x1, y1, z1):
    return Solid.make_box(x1 - x0, y1 - y0, z1 - z0).moved(Location((x0, y0, z0)))


def rod(x, y, z0, z1, r):
    return Solid.make_cylinder(r, z1 - z0, WP(origin=(x, y, z0)))


def beam():
    m = Model('Cantilever 100 x 10 x 10 mm, 10 N')
    m.add('bar', box(0, 0, 0, 100, 10, 10), mat(3500, 0.35, 16))
    m.fix(Plane(x=0), name='clamped end')
    m.force(Plane(x=100), (0, 0, -10), name='tip force')
    for x in (30, 60):
        m.probe(f'top {x}', (x, 5, 10))
    r = m.run(size=2.5, quiet=True)
    I, L = 10 ** 4 / 12, 100
    G_ = 3500 / 2.7
    w = 10 * L ** 3 / (3 * 3500 * I) + 10 * L / (5 / 6 * G_ * 100)
    q = r.data['cases']['load']
    row('beam', 'tip movement', q['stiffness']['tip force']['moves_mm'], w, 'mm', BEAM)
    a, b = q['probes']['top 30']['stress_MPa']['xx'], q['probes']['top 60']['stress_MPa']['xx']
    row('beam', 'root stress, line through the stress at x = 30 and 60', a + (a - b), 6.0, 'MPa', BEAM)
    r.save('validate_beam')
    r.picture('validate_beam')


KT = [[3.1825, .4096, -1.2831, 2.2778, -2.0712], [.1679, -1.5125, 2.8632, -6.0148, 5.2088], [-.2063, 1.1650, -2.0, 4.5357, -3.8337], [.0518, -.2539, .4239, -.9983, .8331]]
KW = [[1.7130, .3626, -1.5767, 3.1870, -2.3673], [.1390, -1.0206, 3.0242, -6.5555, 4.6981], [-.1356, .7242, -2.0075, 4.4847, -3.1644], [.0317, -.1527, .4169, -.9450, .6614]]


def nasa(A, rt, zt):
    """Two misprints in the report: the variable must be 2 z/t (not z/t), and Table 3 shows -1.1525 where its own Fortran listing has -1.5125.
    Only with both corrected do the equations follow the points in its figures 4, 8 and 9 (r/t 0.5: 3.23 in the middle, 2.79 at the surface)."""
    return sum(A[i][j] * rt ** i * abs(2 * zt) ** (2 * j) for i in range(4) for j in range(5))


def hole():
    r, w, t = 5.0, 25.0, 5.0
    m = Model('Plate 50 x 50 x 10 mm with a 10 mm hole')
    m.add('plate', box(0, 0, 0, w, w, t) - rod(0, 0, -1, t + 1, r), mat(70000))
    m.symmetry(Plane(x=0)), m.symmetry(Plane(y=0))
    m.symmetry(Plane(z=0), name='middle plane')                        # half the thickness is modelled, so r/t = 0.5
    m.prescribe(Plane(y=w), lambda x: np.tile([np.nan, 0.01, np.nan], (len(x), 1)), name='end pulled straight')
    m.probe('middle', (r, 0, 0)), m.probe('surface', (r, 0, t)), m.probe('quarter', (r, 0, t / 2))
    q = m.run(size=3, refine=[(Cyl('z', (0, 0), r), 0.6)], quiet=True)
    c = q.data['cases']['given movement']
    p, S = c['probes'], c['reactions']['supports']['end pulled straight']['F_N'][1] / (w * t)
    for n, z, lim in (('middle', 0, 2), ('quarter', .25, 2), ('surface', .5, 3)):
        row('hole', f'stress factor at a hole in a thick plate, {n}', p[n]['stress_MPa']['yy'] / S, nasa(KT, .5, z), '', NASA + '. Ends pulled straight, because only this gives its thin plate value', lim)
    # thin and long: the handbook case
    t, h = 0.5, 75.0
    m = Model('Thin strip 50 mm wide with a 10 mm hole')
    m.add('strip', box(0, 0, 0, w, h, t) - rod(0, 0, -1, t + 1, r), mat(70000))
    m.symmetry(Plane(x=0)), m.symmetry(Plane(y=0)), m.symmetry(Plane(z=0))
    m.pressure(Plane(y=h), -10, name='pull')
    m.probe('middle', (r, 0, 0))
    q = m.run(size=2.5, refine=[(Cyl('z', (0, 0), r), 0.5)], quiet=True)
    s = q.data['cases']['load']['probes']['middle']['stress_MPa']['yy'] / 10
    row('hole', 'thin strip, d/W = 0.2, factor on the full section', s, (2 + 0.8 ** 3) / 0.8, '', HEY, 2.5)


def pin():
    r, w, t = 5.0, 25.0, 5.0
    P = 1000.0
    C = Cyl('z', (0, 0), r)
    b = P / (2 * r * 2 * t)                                          # bearing stress, thickness 10 mm, half of it is modelled
    m = Model('Plate 50 x 50 x 10 mm, hole spread open with 1000 N each way')
    m.add('plate', box(0, 0, 0, w, w, t) - rod(0, 0, -1, t + 1, r), mat(70000))
    m.symmetry(Plane(x=0)), m.symmetry(Plane(y=0)), m.symmetry(Plane(z=0))
    m.prescribe(Plane(y=w), lambda x: np.tile([np.nan, 0.0, np.nan], (len(x), 1)), name='end')
    m.traction(C, lambda x, n: -(2 * P / (math.pi * r * 2 * t)) * np.maximum(-n[..., 1:2], 0) * n, name='pin')
    m.probe('middle', (r, 0, 0)), m.probe('surface', (r, 0, t))
    c = m.run(size=3, refine=[(C, 0.6)], quiet=True).data['cases']['load']
    p, S = c['probes'], c['reactions']['supports']['end']['F_N'][1] / (w * t)
    for n, z in (('middle', 0), ('surface', .5)):                      # the force that holds the end is taken away again with the case above: end straight, no force
        row('pin', f'cosine load on a hole, factor on the bearing stress, {n}', (p[n]['stress_MPa']['yy'] - S * nasa(KT, .5, z)) / b, nasa(KW, .5, z), '', NASA + '. Ends straight and free of force', 3)
    m = Model('Plate 50 x 50 x 5 mm, 1000 N pin in a 10 mm hole')
    m.add('plate', box(-w, -w, 0, w, w, t) - rod(0, 0, -1, t + 1, r), mat(70000))
    for sel in (Plane(y=-w), Plane(z=0), Plane(x=-w)):
        m.spring(sel, (0.01, 0.01, 0.01), name='very soft spring, only stops drifting')
    m.bearing(C, (0, P, 0), case='pin')
    m.traction(C, lambda x, n: -(2 * P / (math.pi * r * t)) * np.maximum(-n[..., 1:2], 0) * n, case='formula')
    for k in ('pin', 'formula'):
        m.pressure(Plane(y=-w), -P / (2 * w * t), case=k, name='pull')
    m.probe('middle', (r, 0, t / 2))
    c = m.run(size=3, refine=[(C, 0.8)], quiet=True, meshes=1).data['cases']
    row('pin', 'pin on one side, bearing() against the pressure formula', c['pin']['probes']['middle']['stress_MPa']['yy'], c['formula']['probes']['middle']['stress_MPa']['yy'], 'MPa', 'the same load written as a formula, same mesh', 0.2)


def ring():
    a, b, t, W = 22.5, 27.5, 1.0, 100.0
    m = Model('Ring 45 / 55 x 2 mm pulled with 200 N')
    m.add('ring', (rod(0, 0, 0, t, b) - rod(0, 0, -1, t + 1, a)) & box(0, 0, -1, 40, 40, t + 1), mat(205000))
    m.symmetry(Plane(x=0)), m.symmetry(Plane(y=0)), m.symmetry(Plane(z=0))
    m.force(Plane(x=0), (0, W / 2, 0), name='pull')
    m.probe('inside', (a, 0, t / 2)), m.probe('outside', (b, 0, t / 2))
    p = m.run(size=0.9, quiet=True).data['cases']['load']['probes']
    A, R = (b - a) * t, (a + b) / 2
    rn = (b - a) / math.log(b / a)
    e = R - rn
    M0 = W * R / 2 * (1 - 2 / math.pi + 2 * e / (math.pi * R))
    row('ring', 'pulled ring, hoop stress beside the load line, inside', p['inside']['stress_MPa']['yy'], W / 2 / A + M0 * (rn - a) / (A * e * a), 'MPa', WIN + '. The formula is a beam theory: +2.3 % at half radii 20 / 30, +0.7 % here, +0.2 % at 24 / 26', 1.5)
    row('ring', 'pulled ring, hoop stress beside the load line, outside', p['outside']['stress_MPa']['yy'], W / 2 / A - M0 * (b - rn) / (A * e * b), 'MPa', WIN, 1.5)
    a, b, P = 20.0, 30.0, 100.0
    m = Model('Hook 40 / 60 x 2 mm, 200 N')
    m.add('hook', (rod(0, 0, 0, t, b) - rod(0, 0, -1, t + 1, a)) & box(0, 0, -1, 40, 40, t + 1), mat(205000))
    m.fix(Plane(x=0)), m.symmetry(Plane(z=0))
    m.force(Plane(y=0), (P, 0, 0))
    th = math.radians(60)
    for n, r in (('inside', a), ('outside', b)):
        m.probe(n, (r * math.cos(th), r * math.sin(th), t / 2))
    p = m.run(size=1.5, quiet=True).data['cases']['load']['probes']
    N = a * a - b * b + (a * a + b * b) * math.log(b / a)
    q = -P / t / N                                                   # the book draws the force the other way round
    A, B, D = q / 2, -q * a * a * b * b / 2, -q * (a * a + b * b)
    for n, r in (('inside', a), ('outside', b)):
        s = p[n]['stress_MPa']
        row('ring', f'quarter hook with an end force, hoop stress at 60 degrees, {n}', s['xx'] + s['yy'], (6 * A * r + 2 * B / r ** 3 + D / r) * math.sin(th), 'MPa', GOL, 0.5)


def plate():
    a, t, q, E, nu = 50.0, 4.0, 1.0, 69000.0, 0.33
    m = Model('Round plate 100 x 4 mm, clamped edge, 1 MPa')
    m.add('plate', rod(0, 0, 0, t, a) & box(0, 0, -1, 60, 60, t + 1), mat(E, nu))
    m.symmetry(Plane(x=0)), m.symmetry(Plane(y=0))
    m.fix(Cyl('z', (0, 0), a), name='clamped edge')
    m.pressure(Plane(z=t), q)
    m.probe('middle, lower side', (0, 0, 0)), m.probe('r = 25', (25 / 2 ** .5, 25 / 2 ** .5, 0))
    p = m.run(size=3, quiet=True).data['cases']['load']['probes']
    D = E * t ** 3 / 12 / (1 - nu ** 2)
    row('plate', 'clamped round plate, movement of the middle', -p['middle, lower side']['u_mm'][2], q * a ** 4 / 64 / D + q * a * a / (4 * 5 / 6 * E / 2 / (1 + nu) * t), 'mm', KIR)
    row('plate', 'clamped round plate, stress in the middle', p['middle, lower side']['stress_MPa']['xx'], 3 * (1 + nu) * q * a * a / (8 * t * t), 'MPa', KIR)


def patch():
    rng = np.random.default_rng(1)
    H = rng.normal(size=(3, 3)) * 1e-3
    fn = lambda x: x @ H.T + 0.01
    e = np.array([H[0, 0], H[1, 1], H[2, 2], H[0, 1] + H[1, 0], H[1, 2] + H[2, 1], H[0, 2] + H[2, 0]])
    wedge = Solid.make_box(5, 6, 20).moved(Location((8, 5, -5), (0, 0, 1), 30))
    iso, tilt = Material(mat(3500, 0.35)), Material('petcf', layers=(1, 2, 3))
    for nm, mt, cut, lim in (('isotropic', iso, wedge, 1e-9), ('printed, layers tilted', tilt, wedge, 1e-9), ('printed, with a round hole (curved elements)', tilt, rod(8, 7, -1, 11, 3), 1e-4)):
        m = Model('Patch test, ' + nm)
        m.add('block', box(0, 0, 0, 20, 15, 10) - cut, mt)
        m.prescribe(All(), fn)
        me = make_mesh(m.bodies, [], 4)
        s = Solution(m, me, 1.0)
        want = mt.D @ e
        err = np.abs(s.sig[0] - want).max() / np.abs(want).max()
        ue = np.abs(s.u[0] - fn(me.X)).max() / np.abs(fn(me.X)).max()
        print(f'   {"ok " if max(err, ue) < lim else "BAD"} patch test {nm}: largest stress error {err:.1e}, movement error {ue:.1e} (share of the value)')
        ROWS.append(dict(group='patch', case='patch test, ' + nm + ': largest error in stress', ours=float(f'{err:.2g}'), reference=0.0, unit='share', diff_percent=float(f'{100 * err:.2g}'), limit_percent=100 * lim, ok=bool(max(err, ue) < lim), source=EXACT))


def layers():
    S = 4.0
    for deg in (0, 45, 90):                                           # angle between the pull and the layers
        b = math.radians(90 - deg)                                    # angle between the pull and the layer normal
        m = Model(f'Printed test bar, {deg} degrees')
        m.add('bar', box(0, 0, 0, 60, 10, 10), 'petcf', layers=(math.cos(b), 0, math.sin(b)))
        m.pressure(Plane(x=60), -S), m.pressure(Plane(x=0), -S)
        m.spring(Plane(x=0), (0.01, 0.01, 0.01), name='very soft spring, only stops drifting')
        m.probe_face('a', Plane(x=0)), m.probe_face('b', Plane(x=60))
        r = m.run(size=4, meshes=1, quiet=True)
        c = r.data['cases']['load']
        E = S * 60 / (c['probes']['b']['u_mm'][0] - c['probes']['a']['u_mm'][0])
        mt = m.mats[0]
        cs, sn = math.cos(b), math.sin(b)
        ref = 1 / (sn ** 4 / mt.E + cs ** 4 / mt.Ez + sn ** 2 * cs ** 2 * (1 / mt.d['Gz'] - 2 * mt.d['nuz'] / mt.E))
        row('layers', f'stiffness pulled at {deg} degrees to the layers', E, ref, 'MPa', OFF, 0.1)
        if deg:
            share = c['used']['across layers']['free'][0]['share']
            sg, ta = S * cs ** 2, S * cs * sn
            row('layers', f'share of the strength across layers, {deg} degrees', share, math.sqrt(sg ** 2 + 3 * ta ** 2) / 8, '', 'the rule in README, by hand', 0.1)


def extras():
    E, L, I = 70000.0, 80.0, 6 * 10 ** 3 / 12
    m = Model('Bar 80 x 6 x 10, other loads')
    m.add('left', box(0, 0, 0, 40, 6, 10), mat(E, 0.3))
    m.add('right', box(40, 0, 0, L, 6, 10), mat(E, 0.3))
    m.fix(Plane(x=0))
    m.remote(Plane(x=L), (L + 30, 3, 5), F=(0, 0, -50), case='far force')
    m.remote(Plane(x=L), (L, 3, 5), M=(0, 1500, 0), case='moment')
    m.weight(g=100, case='weight')
    m.probe_face('tip', Plane(x=L))
    r = m.run(size=2.5, quiet=True, meshes=1)
    c = r.data['cases']
    gl = 'two bodies glued in the middle, ' + BEAM
    sh = lambda F: F * L / (5 / 6 * E / 2.6 * 60)
    row('extras', 'force 30 mm beyond the end (remote), movement of the end', -c['far force']['probes']['tip']['u_mm'][2], 50 * L ** 3 / 3 / E / I + 50 * 30 * L ** 2 / 2 / E / I + sh(50), 'mm', gl)
    row('extras', 'moment on the end (remote), turn of the end', c['moment']['probes']['tip']['turn_deg'][1], math.degrees(1500 * L / E / I), 'deg', gl)
    q = 2.7e-6 * 60 * 9.81 * 100
    row('extras', 'own weight x 100, movement of the end', -c['weight']['probes']['tip']['u_mm'][2], q * L ** 4 / 8 / E / I + q * L * L / 2 / (5 / 6 * E / 2.6 * 60), 'mm', gl)
    m = Model('Bar in two pieces, bonded over a gap')
    m.add('left', box(0, 0, 0, 40, 6, 10), mat(E, 0.3))
    m.add('right', box(40.05, 0, 0, L, 6, 10), mat(E, 0.3))
    m.tie(Plane(x=40).of('left'), Plane(x=40.05).of('right'), gap=0.1)
    m.fix(Plane(x=0))
    m.force(Plane(x=L), (0, 0, -50), name='end')
    r = m.run(size=2, quiet=True, meshes=1)
    row('extras', 'two pieces bonded over a 0.05 mm gap (tie), force on the end', r.data['cases']['load']['stiffness']['end']['moves_mm'], 50 * L ** 3 / 3 / E / I + sh(50), 'mm', BEAM)
    row('extras', 'the same, force that arrives in the support', r.data['cases']['load']['reactions']['support_sum_N'][2], 50, 'N', 'balance', 0.01)
    ring = Ring('z', at=(60, 3), on=5, r=(1, 2.5))
    for what, factor in (('loose', 4), ('screwed', None)):
        m = Model(f'Two bars 80 x 6 x 5 on each other, {what}')
        m.add('low', box(0, 0, 0, L, 6, 5), mat(E, 0.3))
        m.add('high', box(0, 0, 5, L, 6, 10), mat(E, 0.3))
        m.loose('low', 'high') if factor else m.screws('low', 'high', [ring])
        m.fix(Plane(x=0))
        m.force(Plane(x=L), (0, 0, -50), name='end', case='a')
        m.accelerate((0, 0, 981.0), case='b')
        m.weight(g=100, case='c')
        m.combine('sum', a=2, b=-1)
        r = m.run(size=2.5 if factor else 1.5, curvature=12, quiet=True, meshes=1).data
        u = {n: c['largest_displacement_mm']['value'] for n, c in r['cases'].items()}
        if factor:
            row('extras', 'two bars that only touch (loose), force on both', r['cases']['a']['stiffness']['end']['moves_mm'], 4 * 50 * L ** 3 / 3 / E / I + sh(50), 'mm', BEAM + ', two bars of half the height')
            row('extras', 'acceleration of 100 g against own weight x 100', u['b'], u['c'], 'mm', 'must be the same number', 0.001)
            row('extras', 'combined case 2 a - b', u['sum'], 2 * u['a'] - u['b'], 'mm', 'sum by hand, both cases bend the bar the same way', 0.5)
        else:
            row('extras', 'screw ring between two bars, area that is joined', next(iter(r['contact'].values()))['joined_mm2'], math.pi * (2.5 ** 2 - 1), 'mm2', 'area of the ring', 3)
    k = (300.0, 400.0, 500.0)
    m = Model('Block on springs')
    m.add('block', box(0, 0, 0, 20, 20, 10), mat(2e7, 0.3))
    m.spring(Plane(z=0), k)
    m.force(Plane(z=10), (0, 0, -100))
    m.probe_face('top', Plane(z=10))
    r = m.run(size=5, quiet=True, meshes=1)
    row('extras', 'stiff block on a spring support, 500 N/mm', -r.data['cases']['load']['probes']['top']['u_mm'][2], 100 / 500, 'mm', 'force / spring rate', 0.1)
    a, b, t, p = 10.0, 20.0, 5.0, 10.0
    m = Model('Thick cylinder with inside pressure')
    m.add('tube', (rod(0, 0, 0, t, b) - rod(0, 0, -1, t + 1, a)) & box(0, 0, -1, 40, 40, t + 1), mat(E, 0.3))
    m.symmetry(Plane(x=0)), m.symmetry(Plane(y=0)), m.symmetry(Plane(z=0))
    m.pressure(Cyl('z', (0, 0), a), p)
    m.probe('bore', (a, 0, t / 2)), m.probe('outside', (b, 0, t / 2))
    q = m.run(size=2, quiet=True).data['cases']['load']['probes']
    row('extras', 'thick cylinder, hoop stress in the bore', q['bore']['stress_MPa']['yy'], p * (a * a + b * b) / (b * b - a * a), 'MPa', LAME, 1)
    row('extras', 'thick cylinder, outside gets bigger by', q['outside']['u_mm'][0], 2 * p * a * a * b / E / (b * b - a * a), 'mm', LAME, 0.5)


def shaft():
    """second set of checks, written by another person than the solver"""
    E, G_ = 70000.0, 70000.0 / 2.6
    a, L, T = 6.0, 80.0, 5000.0
    m = Model('Round bar 12 x 80 mm, turned by 5 N m')
    m.add('bar', rod(0, 0, 0, L, a), mat(E))
    m.fix(Plane(z=0), name='wall')
    m.remote(Plane(z=L), (0, 0, L), M=(0, 0, T), name='torque')
    m.probe('skin', (a, 0, 40)), m.probe('half way in', (a / 2, 0, 40))
    c = m.run(size=3, quiet=True).data['cases']['load']
    J = math.pi * a ** 4 / 2
    row('shaft', 'round bar in torsion, turn of the end', c['stiffness']['torque']['turns_deg'], math.degrees(T * L / G_ / J), 'deg', TOR, 0.5)
    row('shaft', 'round bar in torsion, shear at the skin (with its sign)', c['probes']['skin']['stress_MPa']['yz'], T * a / J, 'MPa', TOR)
    row('shaft', 'round bar in torsion, shear half way in', c['probes']['half way in']['stress_MPa']['yz'], T / 2 * a / J, 'MPa', TOR, 1)
    row('shaft', 'round bar in torsion, moment in the wall', c['reactions']['supports']['wall']['M_Nmm'][2], -T, 'N mm', 'balance', 0.01)
    a, b, L, M = 16.0, 20.0, 100.0, 40000.0
    m = Model('Tube 40 / 32 x 100 mm bent by 40 N m')
    m.add('tube', rod(0, 0, 0, L, b) - rod(0, 0, -1, L + 1, a), mat(E))
    m.fix(Plane(z=0))
    m.remote(Plane(z=L), (0, 0, L + 77), M=(0, M, 0), name='moment')        # where a pure moment acts must not matter
    m.probe('+x side', (b, 0, 50)), m.probe('-x side', (-b, 0, 50)), m.probe_face('end', Plane(z=L))
    p = m.run(size=3.5, quiet=True).data['cases']['load']['probes']
    I = math.pi * (b ** 4 - a ** 4) / 4
    row('shaft', 'moment on a tube (remote), stress on the +x side (pressed)', p['+x side']['stress_MPa']['zz'], -M * b / I, 'MPa', BEN, 1)
    row('shaft', 'moment on a tube (remote), stress on the -x side (pulled)', p['-x side']['stress_MPa']['zz'], M * b / I, 'MPa', BEN, 1)
    row('shaft', 'moment on a tube (remote), sideways movement of the end', p['end']['u_mm'][0], M * L * L / 2 / E / I, 'mm', BEN, 1)
    a, b, t = 10.0, 20.0, 5.0
    m = Model('Disc 40 / 20 x 5 mm, torque from the bore to the rim')
    m.add('disc', rod(0, 0, 0, t, b) - rod(0, 0, -1, t + 1, a), mat(E))
    m.cylinder(Cyl('z', (0, 0), b), radial=False, axial=True, turning=True, name='rim')
    m.spring(Plane(z=0), (0.01, 0.01, 0.01), name='very soft spring, only stops drifting')
    m.traction(Cyl('z', (0, 0), a), lambda x, n: T / (2 * math.pi * a * a * t) * np.stack([-x[..., 1], x[..., 0], 0 * x[..., 0]], -1) / np.linalg.norm(x[..., :2], axis=-1, keepdims=True), name='torque')
    m.probe_face('bore', Cyl('z', (0, 0), a))
    c = m.run(size=2.5, quiet=True, meshes=1).data['cases']['load']
    row('shaft', 'disc held on its rim by cylinder(), turn of the bore', c['probes']['bore']['turn_deg'][2], math.degrees(T / (4 * math.pi * G_ * t) * (1 / a ** 2 - 1 / b ** 2)), 'deg', 'exact plane solution, shear T / (2 pi r^2 t)', 0.5)
    row('shaft', 'the same, moment in the rim', c['reactions']['supports']['rim']['M_Nmm'][2], -T, 'N mm', 'balance', 0.2)


def bars():
    E, L = 70000.0, 200.0
    m = Model('Hanging bar 10 x 10 x 200 mm, 1000 g')
    m.add('bar', box(-5, -5, 0, 5, 5, L), mat(E, 0.0, rho=7.85))
    m.fix(Plane(z=L), name='ceiling')
    m.weight(g=1000)
    m.probe_face('end', Plane(z=0)), m.probe('150 mm up', (0, 0, 150))
    c = m.run(size=5, quiet=True, meshes=1).data['cases']['load']
    q = 7.85e-6 * 9.81 * 1000                                        # N/mm3
    row('bars', 'hanging bar, own weight, movement of the end', c['probes']['end']['u_mm'][2], -q * L * L / 2 / E, 'mm', 'exact: rho g L^2 / 2 E', 0.1)
    row('bars', 'hanging bar, own weight, stress at 3/4 of its length', c['probes']['150 mm up']['stress_MPa']['zz'], q * 150, 'MPa', 'exact: weight below / area', 0.2)
    row('bars', 'hanging bar, force in the ceiling', c['reactions']['supports']['ceiling']['F_N'][2], q * 100 * L, 'N', 'balance', 0.01)
    L, t, w, p, nu = 100.0, 4.0, 15.0, 0.5, 0.33
    m = Model('Wide plate 100 x 4 mm on two edges, 0.5 MPa')
    m.add('strip', box(0, 0, 0, L, w, t), mat(E, nu))
    m.symmetry(Plane(y=0), name='side'), m.symmetry(Plane(y=w), name='other side')
    for x in (0, L):
        m.prescribe(Plane(x=x), lambda q: np.tile([np.nan, np.nan, 0.0], (len(q), 1)), name=f'edge at x = {x:g}')
    m.spring(Plane(z=0), (0.001, 0, 0), name='very soft spring, only stops drifting')
    m.pressure(Plane(z=t), p)
    m.probe('middle', (L / 2, w / 2, 0))
    c = m.run(size=2.5, quiet=True, meshes=1).data['cases']['load']
    D, s = E * t ** 3 / 12 / (1 - nu ** 2), c['probes']['middle']['stress_MPa']
    row('bars', 'wide plate on two edges, movement of the middle', c['probes']['middle']['u_mm'][2], -(5 * p * L ** 4 / 384 / D + p * L * L / 8 / (5 / 6 * E / 2 / (1 + nu) * t)), 'mm', CYL, 0.5)
    row('bars', 'wide plate on two edges, stress along it', s['xx'], 0.75 * p * L * L / t / t, 'MPa', CYL, 0.5)
    row('bars', 'wide plate on two edges, stress across it', s['yy'], nu * 0.75 * p * L * L / t / t, 'MPa', CYL, 0.5)
    R = c['reactions']['supports']
    row('bars', 'the same, force in one edge (its corners also belong to the sides)', R['edge at x = 0']['F_N'][2], p * L * w / 2, 'N', 'balance', 0.1)
    row('bars', 'the same, the sides must not carry any load: force + 1', 1 + R['side']['F_N'][2], 1, 'N', 'a sliding face pushes only square to itself', 0.1)
    h1, h2, E1, E2, b, L, M = 3.0, 5.0, 200000.0, 70000.0, 8.0, 120.0, 8000.0
    m = Model('Steel 3 mm glued on aluminium 5 mm, bent by 8 N m')
    m.add('steel', box(0, 0, 0, L, b, h1), mat(E1)), m.add('aluminium', box(0, 0, h1, L, b, h1 + h2), mat(E2))
    m.fix(Plane(x=0))
    m.remote(Plane(x=L), (L, b / 2, 4), M=(0, M, 0))
    m.probe_face('end', Plane(x=L))
    pts = (('steel, free side', 0, 'steel', E1), ('steel, at the joint', h1, 'steel', E1), ('aluminium, at the joint', h1, 'aluminium', E2), ('aluminium, free side', h1 + h2, 'aluminium', E2))
    for n, z, body, _ in pts:
        m.probe(n, (L / 2, b / 2, z), body)
    c = m.run(size=2.5, quiet=True, meshes=1).data['cases']['load']['probes']
    zn = (E1 * h1 * h1 / 2 + E2 * h2 * (h1 + h2 / 2)) / (E1 * h1 + E2 * h2)
    k = M / (b * (E1 * (h1 ** 3 / 12 + h1 * (h1 / 2 - zn) ** 2) + E2 * (h2 ** 3 / 12 + h2 * (h1 + h2 / 2 - zn) ** 2)))
    for n, z, _, Ei in pts:
        row('bars', f'two metals glued, bent: {n}', c[n]['stress_MPa']['xx'], Ei * k * (z - zn), 'MPa', LAM, 0.5)
    row('bars', 'two metals glued, bent: turn of the end', c['end']['turn_deg'][1], math.degrees(k * L), 'deg', LAM, 0.5)


def turned():
    """a printed part that is placed with frame= must give the same numbers as the part in its own axes"""
    ax, th = np.array([1, 2, 2]) / 3, math.radians(37)
    K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    out = []
    for Q, o in ((np.eye(3), np.zeros(3)), (np.eye(3) + math.sin(th) * K + (1 - math.cos(th)) * K @ K, np.array([5, -7, 11.0]))):
        v = lambda *q: tuple(Q @ np.array(q, float))
        at = lambda *q: tuple(o + Q @ np.array(q, float))
        m = Model('Printed bar 60 x 10 x 6 mm, layers at 45 degrees')
        m.add('bar', box(0, 0, 0, 60, 10, 6), 'petcf', layers=(1, 0, 1), frame=(tuple(o), *[tuple(Q[:, i]) for i in range(3)]))
        m.fix(Plane(normal=v(-1, 0, 0), at=at(0, 0, 0)))
        m.force(Plane(normal=v(1, 0, 0), at=at(60, 0, 0)), v(0, 3, -10), name='end')
        m.probe('p', at(30, 5, 6))
        r = m.run(size=2.5, quiet=True, meshes=1)
        s = r.s.at(at(30, 5, 6))[1]
        s = Q.T @ np.array([[s[0], s[3], s[5]], [s[3], s[1], s[4]], [s[5], s[4], s[2]]]) @ Q
        out.append((r.data['cases']['load']['stiffness']['end']['moves_mm'], s[0, 0], r.data['bodies']['bar']['volume_mm3']))
    a, b = out
    row('turned', 'printed bar placed with frame=, movement of the end', b[0], a[0], 'mm', 'same part not turned. Layers must turn with the part', 0.1)
    row('turned', 'printed bar placed with frame=, stress along it', b[1], a[1], 'MPa', 'same part not turned. Layers must turn with the part', 0.5)
    row('turned', 'printed bar not turned, stress along it', a[1], 10 * 30 / (10 * 6 ** 2 / 6), 'MPa', 'force x lever / (b h^2 / 6). The stress does not depend on E', 2)


def traps():
    """places where an older version of the toolkit gave wrong numbers"""
    E = 70000.0
    m = Model('Bearing ring bonded in a seat with 0.05 mm gap')
    m.add('housing', box(-20, -20, 0, 20, 20, 8) - rod(0, 0, -1, 9, 11.05), mat(E))
    m.add('ring', rod(0, 0, 0, 8, 11) - rod(0, 0, -1, 9, 6), mat(200000))
    m.tie(Cyl('z', (0, 0), 11).of('ring'), Cyl('z', (0, 0), 11.05).of('housing'), gap=0.12, name='seat')
    m.fix(Plane(y=-20), name='foot')
    m.force(Cyl('z', (0, 0), 6), (0, 100, 0))
    d = m.run(size=4, quiet=True, meshes=1).data
    row('traps', 'round seat bonded over a gap, coarse mesh: bonded area', d['bonded_over_a_gap']['seat']['area_mm2'], 2 * math.pi * 11 * 8, 'mm2', 'area of the seat', 1)
    m = Model('Two blocks bonded over a gap, the support touches the bond')
    m.add('a', box(0, 0, 0, 20, 10, 10), mat(E)), m.add('b', box(20.1, 0, 0, 40, 10, 10), mat(E))
    m.tie(Plane(x=20.1).of('b'), Plane(x=20).of('a'), gap=0.12)
    m.fix(Plane(z=0).of('a'), name='foot')
    m.force(Plane(x=40), (0, 0, -100))
    d = m.run(size=3, quiet=True, meshes=1).data['cases']['load']
    row('traps', 'support that touches a bond: its force', d['reactions']['supports']['foot']['F_N'][2], 100, 'N', 'balance', 0.01)
    row('traps', 'support that touches a bond: false side force + 1', 1 + d['reactions']['supports']['foot']['F_N'][0], 1, 'N', 'balance', 0.1)
    q = Ring('z', at=(20, 20), on=10, r=(6, 7.2))
    me = make_mesh([('block', box(0, 0, 0, 40, 40, 10))], [q], 12, curvature=8)
    from fea import _curved_area
    row('traps', 'narrow ring on a coarse mesh: its area', _curved_area(me.X, me.F[q.mask(me.tri)]).sum(), math.pi * (7.2 ** 2 - 6 ** 2), 'mm2', 'area of the ring', 4)
    v = []
    for size in (None, 6):                                            # angle 40 x 40 x 6, 15 wide, inside radius 0.5
        s = box(0, 0, 0, 40, 15, 6) + box(0, 0, 0, 6, 15, 40)
        s = s.fillet(0.5, [e for e in s.edges() if abs(e.center().X - 6) < 1e-6 and abs(e.center().Z - 6) < 1e-6])
        m = Model('Angle with a 0.5 mm inside radius')
        m.add('angle', s, mat(E, allow=200))
        m.fix(Plane(x=40)), m.force(Plane(z=40), (200, 0, 0))
        v.append(m.run(size=size, quiet=True).data['cases']['load']['verdict']['found_MPa'])
    for n, x in zip(('standard size', 'start size much too big'), v):
        row('traps', f'0.5 mm inside radius, {n}: found stress', x, 247.6, 'MPa', 'own calculation of one half with 0.07 mm elements in the radius, same solver: checks the automatic mesh, not the theory', 3)


def cad():
    """from the CAD kit to the mesh"""
    import geometry
    from fea import _curved_area
    src = 'common/core_parts.py:Motor Plate'
    a, s = geometry.solid(src, simplify=False), geometry.solid(src)
    m = make_mesh([('part', s)], [], 0.6 * 2 * s.volume / s.area, curvature=8)
    J = np.linalg.det(np.einsum('gai,eaj->egij', np.array([dshape10(q) for q in GP]), m.X[m.T]))
    row('cad', 'Motor Plate, volume of the mesh', J.sum() / 24, s.volume, 'mm3', 'exact OpenCascade solid', 0.1)
    row('cad', 'Motor Plate, volume with small chamfers and text left out', s.volume, a.volume, 'mm3', 'exact OpenCascade solid as drawn', 1)
    b = a.bounding_box()
    row('cad', 'Motor Plate, length of the box diagonal', np.linalg.norm(np.ptp(m.X, axis=0)), b.diagonal, 'mm', 'exact OpenCascade solid as drawn', 0.01)
    worst, n = 1.0, 0
    for t, ar, _ in geometry.faces(s):
        if t.startswith(('Plane(', 'Cyl(')) and ar > 5:
            got = _curved_area(m.X, m.F[eval(t).mask(m.tri)]).sum() / ar
            worst, n = got if abs(got - 1) > abs(worst - 1) else worst, n + 1
    row('cad', f'Motor Plate, worst of {n} faces chosen with the text from "fea.py faces": area', worst, 1, 'share', 'exact OpenCascade solid', 3)


ALL = dict(beam=beam, hole=hole, pin=pin, ring=ring, plate=plate, patch=patch, layers=layers, extras=extras, shaft=shaft, bars=bars, turned=turned, traps=traps, cad=cad)


def chart(rows, path):
    import matplotlib.pyplot as plt
    import picture                                                   # noqa: F401  shared look
    q = [r for r in rows if r['reference']][::-1]
    fig, ax = plt.subplots(figsize=(11, 0.34 * len(q) + 1.5))
    for i, r in enumerate(q):
        ax.plot([-r['limit_percent'], r['limit_percent']], [i, i], color='#e2e2e2', lw=9, solid_capstyle='butt', zorder=1)
        ax.plot(r['diff_percent'], i, 'o', ms=8, color='#257de0' if r['ok'] else '#ec4647', zorder=3, mec='white', mew=1)
    ax.axvline(0, color='#666666', lw=1, zorder=2)
    ax.set_yticks(range(len(q)), [r['case'] for r in q], fontsize=10)
    ax.set_xlabel('our value minus reference, % (grey: what we accept, set by how exact the reference is)', color='#666666')
    ax.set_title('Solver check against formulas and published values', loc='left', fontsize=13)
    for s in ('top', 'right', 'left'):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)
    ax.grid(axis='x', color='#eeeeee')
    fig.savefig(path, dpi=130, bbox_inches='tight')
    plt.close(fig)


if __name__ == '__main__':
    todo = sys.argv[1:] or list(ALL)
    os.makedirs(OUT, exist_ok=True)
    f = os.path.join(OUT, 'validation.json')
    old = json.load(open(f, encoding='utf8')) if os.path.exists(f) and os.path.getsize(f) else []
    for n in todo:
        print(n)
        ALL[n]()
    rows = [r for n in ALL for r in (ROWS if n in todo else old) if r['group'] == n]
    txt = json.dumps(rows, indent=1)
    with open(f, 'w', encoding='utf8') as h:
        h.write(txt)
    chart(rows, os.path.join(OUT, 'validation.png'))
    bad = [r['case'] for r in rows if not r['ok']]
    print(f"{len(rows)} rows, {'all inside their limits' if not bad else 'OUTSIDE: ' + ', '.join(bad)}")
