"""Checks of the two solvers.

  python verify.py closed    closed-form cases: elastica, roll-up, Euler column, strip on a drum, friction, balance of forces
  python verify.py mesh      element size study on the chosen finger
  python verify.py solid     beam model against the separate solid-element code, chosen and current finger
  python verify.py pull      the same for contact length and pull-out force on three bars
  python verify.py slide     the same for the pull when a bar has slid 1 mm, bars at several heights
  python verify.py paper     both codes against a published 3D fin ray study
  python verify.py width     3D solid against 2D: how much a 27 mm wide wall gains in stiffness

Each part writes its rows to results/verify_<part>.csv."""
import math
import os
import sys
import time
for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(k, '1')
import numpy as np
import pandas as pd
from scipy.integrate import quad
from scipy.optimize import brentq
from beamfe import Builder, Pair, Rounded, line_nodes
from finger import chosen as pick

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'results')
ROWS = []


def note(check, model, ref, tol, unit='', rel=True, info=''):
    """one line of the result table. tol None means information only"""
    err = abs(model - ref) / (abs(ref) if rel and ref else 1.0)
    ok = '' if tol is None else 'pass' if err <= tol else 'FAIL'
    ROWS.append(dict(check=check, model=round(float(model), 6), reference=round(float(ref), 6), unit=unit,
                     error=round(float(err), 6), error_kind='relative' if rel else 'absolute', limit=tol, result=ok, info=info))
    print(f'{check:62s} {model:12.6g} {ref:12.6g} {unit:8s} err {err:9.2e}  {ok} {info}', flush=True)


def save(part):
    os.makedirs(OUT, exist_ok=True)
    pd.DataFrame(ROWS).to_csv(os.path.join(OUT, f'verify_{part}.csv'), index=False)
    bad = sum(r['result'] == 'FAIL' for r in ROWS)
    print(part, len(ROWS), 'rows,', bad, 'failed')


# ---- closed forms --------------------------------------------------------
def elastica(k2):
    """exact tip of a thin cantilever under a dead load P across its end, k2 = P L^2 / EI.
    Returns x/L, y/L and the end angle"""
    def I(a, g):                       # theta = a - u^2 removes the singular end
        return quad(lambda u: 2 * u * g(a - u * u) / np.sqrt(2 * k2 * (np.sin(a) - np.sin(a - u * u))) if u > 1e-9
                    else 2 * g(a) / np.sqrt(2 * k2 * np.cos(a)), 0, np.sqrt(a), epsabs=1e-11, epsrel=1e-11, limit=400)[0]
    a = brentq(lambda a: I(a, lambda t: 1.0) - 1.0, 1e-6, np.pi / 2 - 1e-9, xtol=1e-13)
    return I(a, np.cos), I(a, np.sin), a


def strip(L, t, n, b=27.0, E=75.0, shear=False):
    B = Builder()
    ids = B.path(line_nodes((0, 0), (L, 0), L / n), t, 'strip')
    f = B.frame(b, E, 0.45)
    if not shear:
        f.ka = 3 * f.EI / f.L0        # no shear, as in the exact solution
    f.fix([ids[0]])
    f.umax = 20.0
    return f, ids, E * b * t ** 3 / 12


def closed():
    L = 100.0
    curve = []
    for n in (5, 10, 20, 40):
        f, ids, EI = strip(L, 1.0, n)
        q, e = np.zeros(f.nd), 3 * ids[-1]
        for k2 in np.arange(0.125, 10.01, 0.125):
            f.fext[e + 1] = k2 * EI / L ** 2
            ok, q, _ = f.newton(q)
            assert ok, (n, k2)
            if k2 in (0.5, 1, 2, 3, 4, 5, 6, 8, 10):
                x, y, a = elastica(k2)
                curve.append((n, k2, (L + q[e]) / L, q[e + 1] / L, q[e + 2], x, y, a))
                if n == 40 and k2 in (1, 2, 5, 10) or k2 == 10:
                    note(f'elastica, {n} elements, PL2/EI {k2:g}: end rise / L', q[e + 1] / L, y, 1e-3 if n == 40 else None)
                if n == 40 and k2 in (1, 2, 5, 10):
                    note(f'elastica, {n} elements, PL2/EI {k2:g}: end angle', q[e + 2], a, 1e-3, 'rad')
    pd.DataFrame(curve, columns=['elements', 'PL2_EI', 'x_L', 'y_L', 'angle', 'x_L_exact', 'y_L_exact', 'angle_exact']) \
        .round(7).to_csv(os.path.join(OUT, 'verify_elastica.csv'), index=False)

    # the solid code on the same case, 100 x 2 mm strip (shear is in the model, it is worth 0.02 %)
    from shapely.geometry import box
    from solidfe import Solid
    t = 2.0
    EI = 75.0 * 27 * t ** 3 / 12
    s = Solid(box(0, 0, L, t), 27.0, 75.0, 0.3, 'stress', h=1.0)
    s.fix(lambda x, z: x < 1e-6)
    end = np.flatnonzero(s.X[:, 0] > L - 1e-6)
    mid = end[np.argmin(abs(s.X[end, 1] - t / 2))]
    load = np.zeros(s.nd)
    for ed, m in zip(s.edges, s.mid):
        if m[0] > L - 1e-6:
            l = np.hypot(*(s.X[ed[1]] - s.X[ed[0]])) / t
            for i, w in zip(ed, (1 / 6, 1 / 6, 2 / 3)):
                load[2 * i + 1] += w * l
    u = np.zeros(s.nd)
    for k2 in (0.5, 1, 2, 3, 4, 5):
        s.fext = load * k2 * EI / L ** 2
        ok, u, _ = s.solve(u, 1e-7, 30)
        assert ok
        note(f'elastica, solid code, PL2/EI {k2:g}: end rise / L', u[2 * mid + 1] / L, elastica(k2)[1], 2e-3)

    # end moment bends the strip into a full circle
    f, ids, EI = strip(L, 1.0, 40)
    q, e = np.zeros(f.nd), 3 * ids[-1]
    for m in np.linspace(0, 1, 41)[1:]:
        f.fext[e + 2] = m * 2 * np.pi * EI / L
        ok, q, _ = f.newton(q)
        assert ok
    note('strip rolled to a circle by an end moment: gap between ends', math.hypot(L + q[e], q[e + 1]), 0.0, 1e-3, 'mm', False)

    # Euler column, one end held, load on the free end: first load where the stiffness matrix turns singular
    f, ids, EI = strip(L, 1.0, 40)
    e = 3 * ids[-1]

    def low(P):
        f.fext[:] = 0
        f.fext[e] = -P
        ok, q, _ = f.newton(np.zeros(f.nd))
        return f.lowest(q)
    P0 = np.pi ** 2 * EI / (4 * L * L)
    f.fext[:] = 0
    note('Euler column, one end held: buckling load', brentq(low, 0.5 * P0, 1.5 * P0, xtol=1e-7), P0, 2e-3, 'N')

    # strip clamped on top of a drum of radius R, weight P hung on its end. It lies on the drum up to the angle a and
    # hangs free from there. On the drum the moment is EI / R, so the pressure per mm is P sin(a) / R
    R, t, n = 30.0, 1.0, 200
    Rm = R + t / 2
    for P in (0.6, 1.2):
        f, ids, EI = strip(L, t, n)
        k = 2 * P / EI

        def free(a):                                            # length, reach and drop of the free part, and its end angle
            top = math.sin(a) + EI / (2 * P * Rm ** 2)
            if top >= 1.0:
                return 1e9, 0.0, 0.0, 0.0
            b = math.asin(top)
            g = lambda h: quad(lambda u: 2 * u * h(b - u * u) / math.sqrt(k * (top - math.sin(b - u * u))) if u > 1e-9
                               else 2 * h(b) / math.sqrt(k * math.cos(b)), 0, math.sqrt(b - a), epsabs=1e-10, epsrel=1e-10, limit=400)[0]
            return g(lambda v: 1.0), g(math.cos), g(math.sin), b
        a = brentq(lambda a: free(a)[0] + Rm * a - L, 0.0, math.asin(1 - EI / (2 * P * Rm ** 2)) - 1e-6, xtol=1e-10)
        _, reach, drop, b = free(a)
        drum = Rounded((0.0, -Rm), R)
        f.pairs = [Pair(ids, np.full(len(ids), t / 2), np.tile([0.0, -1.0], (len(ids), 1)), np.full(len(ids), L / n), drum, 0.0)]
        q, e, f.umax = np.zeros(f.nd), 3 * ids[-1], 4.0
        for p in np.linspace(0, P, 25)[1:]:
            f.fext[e + 1] = -p
            ok, v, _ = f.newton(q)
            if not ok:                                          # the first touch needs the solver with drag
                ok, v = f.settle(q)
            assert ok, p
            q = v
        r = f.pairs[0].report(f.X, q)
        last = np.flatnonzero(r['act'])[-1]
        note(f'strip on a drum, {P:g} N on the end: length lying on the drum', last * L / n, Rm * a, None, 'mm', False, f'{math.degrees(a):.0f} deg of the drum')
        note(f'strip on a drum, {P:g} N on the end: end drops by', -q[e + 1], Rm * (1 - math.cos(a)) + drop, 5e-3, 'mm')
        note(f'strip on a drum, {P:g} N on the end: pressure per mm', np.median(r['N'][5:last - 10]) / (L / n), P * math.sin(a) / Rm, 0.05, 'N/mm')
        f.pairs[0].kn = 100 * f.pairs[0].kn                     # a hard contact spring brings the contact end to its place
        ok, q, _ = f.newton(q)
        assert ok
        last = np.flatnonzero(f.pairs[0].report(f.X, q)['act'])[-1]
        note(f'the same with a 100 times harder contact spring: length on the drum', last * L / n, Rm * a, 0.6, 'mm', False)

    # bar pressed on a stiff strip and dragged: the drag settles at mu x normal force
    f, ids, EI = strip(40.0, 8.0, 80, E=75000.0)
    f.fix([ids[0], ids[-1]])
    bar = Rounded((20.0, 4.0 + 10.0), 10.0)
    f.pairs = [Pair(ids, np.full(len(ids), 4.0), np.tile([0.0, 1.0], (len(ids), 1)), np.full(len(ids), 0.5), bar, 0.3)]
    r = f.push(bar, (0.0, -1.0), 0.2, lambda r: False, 0.05, 0.05)
    r = f.push(bar, (1.0, 0.0), 1.0, lambda r: False, 0.05, 0.05, q0=r[-1]['q'])
    F = r[-1]['rep'][0]['F']
    note('bar dragged over a strip with mu 0.3: drag / normal force', abs(F[0] / F[1]), 0.3, 1e-2)

    # forces of the object and of the held base must cancel in a real grip
    from finger import Soft
    from cases import grip, bar as rod
    c = grip(Soft(), rod(40), 65.0, fmax=40)
    f, q = c['frame'], c['rows'][-1]['q']
    inner, _ = f.internal(q, False)
    base = inner[f.fixed].reshape(-1, 3).sum(0)
    push = sum(p['F'] for p in c['rows'][-1]['rep'])
    note('finger on a 40 mm bar: base reaction + contact forces, x', base[0] + push[0], 0.0, 1e-3, 'N', False, f'grip {c["F"][-1]:.1f} N')
    note('finger on a 40 mm bar: base reaction + contact forces, z', base[1] + push[1], 0.0, 1e-3, 'N', False)


# ---- finger models -------------------------------------------------------
def mesh():
    from cases import grip, grip_cases, at_force
    s = pick()
    ref = {}
    for h in (0.25, 0.5, 1.0, 2.0, 4.0):
        for nm in ('tip', 'b40'):
            t = time.time()
            c = grip(s, *grip_cases(s)[nm], h=h, fmax=41)
            for F in (20, 40):
                v = at_force(c, 'd', F)
                ref.setdefault((nm, F), v)
                note(f'element size {h:g} mm, {nm}: travel at {F} N', v, ref[nm, F], 0.03 if h == 1.0 else None, 'mm',
                     info=f'{len(c["frame"].X)} nodes, {time.time() - t:.1f} s')


def solid_model(s, h, plane='strain', E=75.0):
    """the same finger with solid elements. Plane strain is a little too stiff for 27 mm width, so E is
    brought down to the 3D value (see the width check)"""
    from finger import WIDE
    from solidfe import Solid
    m = Solid(s.polygon(), s.width, E * WIDE * (1 - 0.45 ** 2) if plane == 'strain' else E * WIDE, 0.45, plane, h=h)
    m.fix(lambda x, z: z < s.z0 + 1e-6)
    if s.kind == 'current':                                              # the rail holds the outer back face
        m.fix(lambda x, z: (x > 39.7) & (z <= s.hs), (0,))
    return m


def solid():
    """same loads, two codes: forces and tip movement at the same travel"""
    from cases import grip, grip_cases, contact
    from finger import Current
    rows = []
    for name, s, cases, h in (('chosen', pick(), ('tip', 'mid', 'b40'), 0.8), ('current', Current(), ('tip', 'mid'), 2.0)):
        for nm in cases:
            shape, z = grip_cases(s)[nm]
            c = grip(s, shape, z, fmax=50 if name == 'chosen' else 41)
            m = solid_model(s, h)
            end = c['d'][-1]
            start = shape.c - np.array([end, 0])
            shape.c = start.copy()
            m.add_touch(lambda x, zz, nx, nz: (nx < -0.6) & (x < 12), shape, 0.3)
            for plate, sel in s.shell_plates():
                m.add_touch(lambda x, zz, nx, nz, sel=sel: (nx > 0.6) & sel(x, zz), plate, 0.2)
            t = time.time()
            r = m.push(shape, (1, 0), np.linspace(end / 14, end, 14))
            tip = np.argmin((m.X[:, 0] - s.front_x(s.L - 2.5, 0.0)) ** 2 + (m.X[:, 1] - s.L + 2.5) ** 2)
            fr, i = c['frame'], c['rows'][0]
            ids = s.front_ids if s.kind == 'soft' else s.nose_ids
            k = ids[np.argmin(abs(fr.X[ids, 1] - s.L + 2.5))]
            for q in r[1:]:
                F2, tx2 = q['rep'][0]['F'][0], q['u'][2 * tip]
                F1 = np.interp(q['d'], c['d'], c['F'])
                tx1 = np.interp(q['d'], c['d'], [v['q'][3 * k] for v in c['rows']])
                rows.append(dict(finger=name, case=nm, travel_mm=q['d'], F_beam=F1, F_solid=F2, tip_x_beam=tx1, tip_x_solid=tx2))
            d = pd.DataFrame(rows)
            d = d[(d.finger == name) & (d.case == nm)]
            for F in (20, 40):
                a, b = np.interp(F, np.r_[0, d.F_beam], np.r_[0, d.travel_mm]), np.interp(F, np.r_[0, d.F_solid], np.r_[0, d.travel_mm])
                note(f'{name} finger, {nm}: travel at {F} N, beam against solid', a, b, 0.10, 'mm',
                     info=f'{len(m.X)} solid nodes, {time.time() - t:.0f} s' + (' stopped early' if r[-1].get('fail') else ''))
                a, b = np.interp(F, np.r_[0, d.F_beam], np.r_[0, d.tip_x_beam]), np.interp(F, np.r_[0, d.F_solid], np.r_[0, d.tip_x_solid])
                note(f'{name} finger, {nm}: tip moves back at {F} N', a, b, 0.5, 'mm', rel=False)
            pd.DataFrame(rows).round(5).to_csv(os.path.join(OUT, 'verify_solid_curves.csv'), index=False)


def _solid_grip(s, h, shape, c):
    """the solid-element code closes on the same shape as the beam run c until it feels 20 N"""
    from cases import at_force
    first = shape.c - np.array([c['d'][-1], 0.0])
    m = solid_model(s, h)
    m.add_touch(lambda x, zz, nx, nz: (nx < -0.1) & (x < s.front_x(zz, 0.0) + 1.0), shape, 0.3)
    for plate, sel in s.shell_plates():
        m.add_touch(lambda x, zz, nx, nz, sel=sel: (nx > 0.6) & sel(x, zz), plate, 0.2)
    d = at_force(c, 'd', 20)                                      # travel that gives 20 N, found in a few tries
    for _ in range(5):
        shape.c = first.copy()
        for q in m.touch:
            q.T, q.was = 0.0 * q.T, 0.0 * q.T > 1
        r = m.push(shape, (1, 0), np.linspace(d / 8, d, 8))
        F = [v['rep'][0]['F'][0] for v in r]
        if abs(F[-1] - 20) < 0.05:
            break
        d += (20 - F[-1]) * (r[-1]['d'] - r[-2]['d']) / (F[-1] - F[-2])
    return m, r, first, F


def slide():
    """pull when a bar has slid 1 mm, bar at several heights, beam model against the solid-element code"""
    from cases import bar, grip, pull_out, slide as at_1mm
    from finger import Current
    jobs = [('chosen', d, b) for d, b in ((20, 12), (20, 20), (20, 28), (20, 40), (40, 22), (40, 26), (40, 40), (80, 42))]
    jobs += [('current', d, b) for d, b in ((20, 28), (40, 40), (80, 42))]
    for name, d, below in jobs:
        s, h = (pick(), 0.8) if name == 'chosen' else (Current(), 1.5)
        t, shape = time.time(), bar(d)
        c = grip(s, shape, s.L - below, fmax=24.0)
        beam = at_1mm(*pull_out(c)[:2])
        m, r, first, F = _solid_grip(s, h, shape, c)
        shape.c = first + np.array([r[-1]['d'], 0.0])
        out = m.push(shape, (0, 1), np.arange(0.25, 1.6, 0.25), u0=r[-1]['u'])
        solid = float(np.interp(1.0, [w['d'] for w in out], [w['rep'][0]['F'][1] for w in out]))
        note(f'{name} finger, {d} mm bar, centre {below} mm below the tip: pull at 1 mm', beam, solid, 2.0, 'N', False, f'{time.time() - t:.0f} s')


def pull():
    """the responses that decide the design: contact on three bars at 20 N and the force to pull a bar out"""
    from cases import grip, grip_cases, at_force, pull_out
    from finger import Current
    for name, s, h in (('chosen', pick(), 0.8), ('current', Current(), 1.5)):
        for nm in ('b20', 'b40', 'b80'):
            t = time.time()
            shape, z = grip_cases(s)[nm]
            c = grip(s, shape, z)
            beam = [at_force(c, 'wrap', 20), at_force(c, 'arc', 20), pull_out(c)[1].max()]
            m, r, first, F = _solid_grip(s, h, shape, c)
            p = r[-1]['rep'][0]
            on = p['act'] & (p['N'] > 1e-3)
            v = p['p'][on] - shape.c
            a = np.degrees(np.arctan2(v[:, 1], v[:, 0]))
            shape.c = first + np.array([r[-1]['d'], 0.0])
            out = m.push(shape, (0, 1), np.arange(0.5, 95, 0.5), lambda w: w['rep'][0]['F'][0] < 0.3 and shape.c[1] > s.L, u0=r[-1]['u'])
            hold = max(w['rep'][0]['F'][1] for w in out)
            info = f'{len(m.X)} solid nodes, {time.time() - t:.0f} s' + (', stopped early' if out[-1].get('fail') else '')
            what = f'{name} finger, {nm[1:]} mm bar at {F[-1]:.1f} N: '
            note(what + 'wrap angle', beam[0], a.max() - a.min(), 3.0, 'deg', False, info)
            note(what + 'contact length', beam[1], p['w'][on].sum(), 2.0, 'mm', False)
            note(what + 'pull-out force', beam[2], hold, 0.10, 'N')
    kept()


def kept():
    """pull-out with the grip force kept: friction only on a flat block, and the same path walked again with the position given"""
    from cases import _back_to, block, grip, grip_cases, pull_kept
    s = pick()
    c = grip(s, block(30.0), 20.0, fmax=22.0)                                 # on the flat lower part of the front
    note('flat block, grip force kept at 20 N: pull', float(np.interp(4.0, *pull_kept(c, dmax=5.0)[:2])), 0.3 * 20, 0.02, 'N')
    for nm in ('b20', 'b40', 'b80'):
        c = grip(s, *grip_cases(s)[nm], fmax=22.0)
        u, pull, opened = pull_kept(c)
        f, pr, q = c['frame'], c['pair'], _back_to(c, 20.0)
        at, F = pr.obj.c.copy(), []
        for a, b in zip(u[1:], opened[1:]):
            pr.obj.c = at + np.array([-b, a])
            ok, q, _ = f.newton(q)
            for p in f.pairs:
                p.commit(f.X, q)
            F.append(pr.report(f.X, q)['F'] if ok else [np.nan, np.nan])
        F = np.array(F)
        what = f'{nm[1:]} mm bar, grip force kept, path walked again: '
        note(what + 'grip force furthest from 20 N', F[np.abs(F[:, 0] - 20).argmax(), 0], 20.0, 0.01, 'N')
        note(what + 'largest pull', F[:, 1].max(), pull.max(), 0.01, 'N')


def width():
    """3D solid of the bare finger, push at one height: which E makes the 2D model right"""
    from finger import WIDE
    from solidfe import Solid, mesh_polygon, spl
    from solid3d import Solid3
    s = pick()
    P = s.polygon(fillet=0.8)
    X2, T2 = mesh_polygon(P, 1.4)
    nu = 0.45
    for z in (s.zmid() + 8, s.L - 12):
        front = np.flatnonzero(np.abs(X2[:, 0] - s.front_x(X2[:, 1], 0.0)) < 1e-3)
        n0 = front[np.argmin(abs(X2[front, 1] - z))]
        F = {}
        for plane in ('stress', 'strain'):
            m = Solid(P, 27.0, 75.0, nu, plane, mesh=(X2, T2))
            m.free = np.arange(m.nd)
            fx = np.flatnonzero(X2[:, 1] < s.z0 + 1e-6)
            held = np.r_[2 * fx, 2 * fx + 1, 2 * n0]
            _, K = m.residual(np.zeros(m.nd))
            u = np.zeros(m.nd)
            u[2 * n0] = 1.0
            fr = np.setdiff1d(np.arange(m.nd), held)
            u[fr] = spl.splu(K[fr][:, fr]).solve(-(K @ u)[fr])
            F[plane] = (K @ u)[2 * n0]
        m = Solid3(X2, T2, (0, 5, 9.5, 13.5), 75.0, nu)
        m.fix(np.flatnonzero(m.X[:, 2] < s.z0 + 1e-6))
        m.fix(np.flatnonzero(m.X[:, 1] < 1e-9), (1,))
        line = [n0 + m.n2 * k for k in range(len(m.yn))]
        u, R = m.linear({3 * i: 1.0 for i in line})
        F3 = 2 * sum(R[3 * i] for i in line)
        note(f'push at z {z:.0f}: 3D stiffness / plane stress stiffness', F3 / F['stress'], WIDE, 0.03, info=f'plane strain gives {F["strain"] / F["stress"]:.3f}, {m.nd} unknowns')


# ---- published 3D study ----------------------------------------------------
PAPER = dict(H=100.0, W=35.0, b=30.0, E=26.0, nu=0.48, mu=0.25)       # arXiv 2506.00494
PAPER_CASES = {(2.0, 0.8, 16.0): 11.1, (4.0, 1.6, 11.32): 94.1, (3.31, 1.6, 10.0): 61.3, (1.5, 1.6, 10.0): 16.0}


def paper_polygon(tw, tr, s):
    from shapely.geometry import Polygon, box
    from shapely.ops import unary_union
    H, W = PAPER['H'], PAPER['W']
    hyp = math.hypot(W, H)
    tri = Polygon([(0, 0), (W, 0), (0, H)])
    g = tri.difference(Polygon([(tw, tw), (W - tw * hyp / H - tw * W / H, tw), (tw, H - tw * hyp / W - tw * H / W)]))
    i = 1
    while True:                                                       # clear gap s between ribs, first one above the base wall
        z = tw + s * i + tr * (i - 0.5)
        if W * (1 - z / H) - tw * hyp / H - tw < 1.0:
            return g.buffer(0)
        g = unary_union([g, box(0, z - tr / 2, W, z + tr / 2).intersection(tri)])
        i += 1


def paper():
    """right triangle finger, 20 mm bar pushed 25 mm into the middle. The paper gives no rib positions"""
    from solidfe import Solid
    for (tw, tr, s), F in PAPER_CASES.items():
        t = time.time()
        m = Solid(paper_polygon(tw, tr, s), PAPER['b'], PAPER['E'], PAPER['nu'], 'strain', h=max(0.9 * tr, 0.7))
        m.fix(lambda x, z: z < 1e-6)
        c = Rounded((-10.0, 50.0), 10.0)
        m.add_touch(lambda x, z, nx, nz: (nx < -0.99) & (x < 1e-6), c, PAPER['mu'])
        r = m.push(c, (1, 0), np.linspace(1, 25, 25))
        note(f'published ANSYS 3D, walls {tw:g}, ribs {tr:g}, gap {s:g}: force at 25 mm', r[-1]['rep'][0]['F'][0], F, 0.10, 'N',
             info=f'{time.time() - t:.0f} s')


if __name__ == '__main__':
    part = sys.argv[1] if len(sys.argv) > 1 else 'closed'
    t0 = time.time()
    os.makedirs(OUT, exist_ok=True)
    globals()[part]()
    save(part)
    print('%.0f s' % (time.time() - t0))
