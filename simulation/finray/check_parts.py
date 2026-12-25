"""Strength checks of the printed parts with the solid-element code.

  python check_parts.py foot     soft finger with its real foot, held only by contact with the shell and the seat
  python check_parts.py shell    hard shell under the forces found in 'foot' (run foot first)
  python check_parts.py hard     hard finger, 50 N on the pad

Results go to results/check_parts.csv, stress maps to figures/."""
import json
import os
import sys
import time
for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(k, '1')
import numpy as np
import pandas as pd
from shapely.geometry import Point
from beamfe import Rounded
from solidfe import Solid
from finger import WIDE, chosen as pick
from cases import grip, grip_cases, pull_out
import doe_hard
import parts as P

HERE = os.path.dirname(os.path.abspath(__file__))
RES, FIG = os.path.join(HERE, 'results'), os.path.join(HERE, 'figures')
E_SOFT = 75.0
E_HARD, NU_HARD = 3500.0, 0.35                 # PET-CF in the print plane
SHORT, HELD = 16.0, 10.0                       # MPa allowed for a short pull and for a grip held for hours, in plane
# load cases of the foot: load case of cases.py, grip force in N, then pulled out or not, name in the figures
CASES = dict(tip=('tip', 40, False, 'bar at the tip'), mid=('mid', 40, False, 'bar in the middle'), pull20=('b20', 20, True, '20 mm bar pulled'),
             pull40=('b20', 40, True, '20 mm bar pulled'), pull20_b40=('b40', 20, True, '40 mm bar pulled'), pull20_b80=('b80', 20, True, '80 mm bar pulled'))
ROWS = []


def note(part, case, what, value, unit, limit=None, info=''):
    ok = '' if limit is None else 'pass' if value <= limit else 'FAIL'
    ROWS.append(dict(part=part, case=case, what=what, value=round(float(value), 4), unit=unit, limit=limit, result=ok, info=info))
    print(f'{part:6s} {case:14s} {what:56s} {value:9.3f} {unit:6s} {"" if limit is None else "limit %g" % limit} {ok} {info}', flush=True)


def store(part):
    f = os.path.join(RES, 'check_parts.csv')
    old = pd.read_csv(f) if os.path.exists(f) else pd.DataFrame(columns=['part'])
    pd.concat([old[old.part != part], pd.DataFrame(ROWS)]).to_csv(f, index=False)


def slab(x0, x1, z0, z1, r=0.3):
    """rigid block with small edge radius"""
    return Rounded(((x0 + x1) / 2, (z0 + z1) / 2), r, (x1 - x0) / 2 - r, (z1 - z0) / 2 - r)


def foot(h=1.0):
    """tip, mid: 40 N at the tip and in the middle. pull: a bar held with 20 or 40 N is pulled toward the fingertip"""
    s = pick()
    poly = P.soft_part(s)
    L, t = P.LIP, P.TONGUE
    loads, maps = {}, []
    for nm, (case, top, pull, text) in CASES.items():
        shape, z = grip_cases(s)[case]
        c = grip(s, shape, z, fmax=top + 1)
        free = pull_out(c, top)[1].max() if pull else 0
        end = c['d'][-1]
        m = Solid(poly, s.width, E_SOFT * WIDE * (1 - 0.45 ** 2), 0.45, 'strain', h=h, near=[(L['x0'] + 0.5, L['z'], 1.5, 0.3), (L['x0'], P.HEAD_Z, 1.5, 0.4)])
        shape.c = shape.c - np.array([end, 0])
        obj = m.add_touch(lambda x, zz, nx, nz: (nx < -0.1) & (x < s.front_x(zz, 0.0) + 1.0) & (zz > s.z0), shape, 0.3)
        m.add_touch(lambda x, zz, nx, nz: (nz < -0.9) & (zz < 0.1), slab(-10, 60, -20, 0.0), 0.2)            # seat
        lip = m.add_touch(lambda x, zz, nx, nz: ((nz > 0.9) & (abs(zz - L['z'] - P.SQUEEZE) < 0.1)) | ((nz < -0.9) & (abs(zz - P.HEAD_Z) < 0.1))
                          | ((nx > 0.2) & (x < L['x0'] + 1) & (zz > L['z'] - 0.1) & (zz < P.HEAD_Z + 0.1)), slab(L['x0'], 60, L['z'], P.HEAD_Z, L['r']), 0.2)
        m.add_touch(lambda x, zz, nx, nz: (nx > 0.9) & (zz < L['z']) & (x > 5), slab(L['stem'], 60, -20, L['z']), 0.2)
        web = [m.add_touch(lambda x, zz, nx, nz, sel=sel: (nx > 0.6) & sel(x, zz) & (zz > P.HEAD_Z) & (x > 5) & ((x > s.wb - 0.1) | (zz > s.zk)), plate, 0.2)
               for plate, sel in s.shell_plates()]
        tong = m.add_touch(lambda x, zz, nx, nz: (abs(nz) > 0.9) & (x > s.wb - 2) & (zz > t['z0'] - 0.5) & (zz < t['z1'] + 0.5),
                           slab(s.wb - t['d'], 60, t['z0'], t['z1']), 0.2)
        m.fix(lambda x, zz: (abs(x - P.SCREW_X) < 4) & (zz < P.HEAD_Z + 0.01) & (zz > P.HEAD_Z - 0.01), (0,))      # washer in its hole
        t0 = time.time()
        r = m.push(shape, (1, 0), np.r_[0.0, np.linspace(end / 14, end * 1.4, 19)], stop=lambda q: q['rep'][0]['F'][0] >= top)
        F = np.array([q['rep'][0]['F'][0] for q in r])
        d = np.array([q['d'] for q in r])
        note('foot', nm, 'force reached', F[-1], 'N', info=f'{len(m.X)} nodes, {time.time() - t0:.0f} s' + (' stopped early' if r[-1].get('fail') else ''))
        for F0 in (20, 40):
            if F[-1] >= F0 - 0.6:
                note('foot', nm, f'travel at {F0} N, real foot held by the shell', np.interp(F0, F, d), 'mm')
                note('foot', nm, f'travel at {F0} N, walls clamped at z = 13 (beam model)', np.interp(F0, c['F'], c['d']), 'mm')
        q = r[-1]
        if pull:
            r = m.push(shape, (0, 1), np.arange(0.5, 95, 0.5), lambda w: w['rep'][0]['F'][0] < 5 and shape.c[1] > s.L, u0=q['u'])
            q = max(r, key=lambda w: w['rep'][0]['F'][1])
            note('foot', nm, 'largest pull toward the fingertip', q['rep'][0]['F'][1], 'N', info=f'after {q["d"]:.1f} mm, grip force then {q["rep"][0]["F"][0]:.0f} N, free after {r[-1]["d"]:.1f} mm' + (' stopped early' if r[-1].get('fail') else ''))
            note('foot', nm, 'the same with walls clamped at z = 13 (beam model)', free, 'N')
            shape.c = shape.c + np.array([0.0, q['d'] - r[-1]['d']])
        e, _, _ = m.principal(q['u'])
        cen = m.centre()
        low = cen[:, 1] < s.z0
        note('foot', nm, 'peak strain below z = 13', 100 * np.percentile(e[low], 99.5), '%', 15)
        note('foot', nm, 'peak strain above z = 13', 100 * np.percentile(e[~low], 99.5), '%', 15)
        a = q['rep'][2]                                                      # lip: split into toe pull and plate
        up = (a['p'][:, 1] < L['z'] + 1.5) & (a['N'] > 0)
        note('foot', nm, 'pull of the toe on the lip', a['N'][up].sum(), 'N')
        k = np.argmin((m.X[:, 0] - 0) ** 2 + (m.X[:, 1] - P.HEAD_Z - 2) ** 2)
        note('foot', nm, 'front of the foot lifts by', q['u'][2 * k + 1], 'mm', 1.0)
        k = np.argmin((m.X[:, 0] - s.wb) ** 2 + (m.X[:, 1] - P.HEAD_Z) ** 2)
        note('foot', nm, 'rear of the foot lifts by', q['u'][2 * k + 1], 'mm', 1.0)
        # forces on the shell: every contact point of lip, web and tongue
        pts = []
        for i, touch in enumerate(m.touch):
            if touch is obj or i == 1:
                continue
            x = m.X + q['u'].reshape(-1, 2)
            p, g, n, tau, cur, act, N, T, slip = touch.state(x)
            f = -(N[:, None] * n - T[:, None] * tau)
            pts += [[*p[j], *f[j]] for j in np.flatnonzero(act)]
        loads[nm] = dict(force=float(F[-1]), points=np.round(pts, 4).tolist())
        maps.append((m, q['u'], 100 * e, f'{text}, {F[-1]:.0f} N grip', shape))
    json.dump(loads, open(os.path.join(RES, 'shell_loads.json'), 'w'))
    picture(maps, 'peak strain, %', 10, 'Soft finger with its real foot, held by contact with the shell. Strain at true movement. Simulated.', 'stress_foot.png')


def picture(maps, label, vmax, title, name, scale=1.0, high=6.6):
    """colour maps side by side with one scale. maps = [(model, movement, value per element, title, bar or None)]"""
    from style import plt, save, INK, SOFT_INK
    from matplotlib.collections import PolyCollection
    from matplotlib.colors import LinearSegmentedColormap
    ramp = LinearSegmentedColormap.from_list('b', ['#eef5fd', '#9dc8f7', '#338ced', '#1757ac', '#0e2d5c'])
    rows = 1 + (len(maps) > 4)
    n = (len(maps) + rows - 1) // rows
    fig, ax = plt.subplots(rows, n, figsize=(3.7 * n + 1.2, high * rows), sharex=True, sharey=True, layout='constrained', squeeze=False)
    for a, (m, u, val, t, bar) in zip(ax.flat, maps):
        x = m.X + scale * u.reshape(-1, 2)
        c = PolyCollection(x[m.T[:, [0, 3, 1, 4, 2, 5]]], array=val, cmap=ramp, clim=(0, vmax), edgecolors='face', lw=0.2)
        a.add_collection(c)
        if bar is not None:
            a.add_patch(plt.Circle(bar.c, bar.r, fc='#eeeeee', ec=INK, lw=0.8))
        a.set_aspect('equal')
        a.set_title(t, fontsize=10)
    if maps[0][4] is not None:
        a.set_xlim(-24, 40)
        a.set_ylim(-6, 84)
    else:
        a.autoscale_view()
    fig.supxlabel('x behind the pad plane, mm', fontsize=10, color=SOFT_INK)
    fig.supylabel('z above the seat, mm', fontsize=10, color=SOFT_INK)
    b = fig.colorbar(c, ax=ax, shrink=0.6, pad=0.02, extend='max')
    b.set_label(label)
    b.outline.set_visible(False)
    fig.suptitle(title, x=0.01, ha='left', fontsize=12)
    save(fig, os.path.join(FIG, name))


def scaled(poly, cut, h, near=None):
    """plane stress model, the width that holes and pockets take away (function cut) is built into E"""
    base = Solid(poly, P.W, 1.0, NU_HARD, 'stress', h=h, near=near)
    q = base.centre()
    w = np.clip(1.0 - cut(q[:, 0], q[:, 1]) / P.W, 0.05, 1.0)
    return Solid(poly, P.W, E_HARD * w, NU_HARD, 'stress', mesh=(base.X, base.T)), w


def push_nodes(m, pts):
    """spreads point forces on the nearest outside edge nodes"""
    ed = np.unique(m.edges)
    for x, z, fx, fz in pts:
        d = np.hypot(m.X[ed, 0] - x, m.X[ed, 1] - z)
        i = ed[np.argsort(d)[:3]]
        m.fext[2 * i] += fx / 3
        m.fext[2 * i + 1] += fz / 3


def peak(m, u, w, skip):
    """stress per element (mean of the three Gauss points, the larger of tension and compression), and away from
    the point loads the largest tension and the largest compression with their places"""
    F, e = m._strain(u)
    s = np.einsum('eij,egj->egi', m.D, e).mean(1) / w[:, None]
    a, b = 0.5 * (s[:, 0] + s[:, 1]), np.sqrt((0.5 * (s[:, 0] - s[:, 1])) ** 2 + s[:, 2] ** 2)
    c = m.centre()
    keep = np.flatnonzero(~skip(c[:, 0], c[:, 1]))
    i, j = keep[np.argmax((a + b)[keep])], keep[np.argmin((a - b)[keep])]
    return np.maximum(np.abs(a + b), np.abs(a - b)), ((a + b)[i], c[i]), ((b - a)[j], c[j])


PRELOAD = 550.0                                  # N, about 0.5 N m on the M5 screw


def bolted(m, top):
    """screw preload on the washer ring, foot on the seat by contact only"""
    ring = np.flatnonzero((abs(m.X[:, 0] - P.SCREW_X) < 5) & (abs(m.X[:, 1] - top) < 1e-6))
    ring = ring if len(ring) else np.flatnonzero((abs(m.X[:, 0] - P.SCREW_X) < 5) & (abs(m.X[:, 1] - top) < 0.6))
    m.fext[2 * ring + 1] -= PRELOAD / len(ring)
    m.touch = []
    m.add_touch(lambda x, z, nx, nz: (nz < -0.9) & (abs(z) < 0.05), slab(-20, 80, -30, 0.0), 0.2, kc=2000.0)
    m.fixed[:] = False
    m.fix(lambda x, z: (abs(x - P.SCREW_X) < 4) & (abs(z) < 0.01), (0,))
    u = np.zeros(m.nd)
    u[1::2] = -0.001
    ok, u, _ = m.solve(u, 1e-3, 60)
    return ok, u


def shell():
    s = pick()
    poly, pocket = P.shell_part(s)
    r = P.SCREW['clear'] / 2

    def cut(x, z):
        hole = np.where(z < P.HEAD_Z, 2 * np.sqrt(np.maximum(r * r - (x - P.SCREW_X) ** 2, 0)), 0.0)
        inside = np.array([pocket.contains(Point(q)) for q in zip(x, z)])
        return np.where(inside, P.W - P.POCKET['floor'], hole)
    loads = json.load(open(os.path.join(RES, 'shell_loads.json')))
    x0 = s.wb + P.WEB
    near = [(x0, P.HEAD_Z, 3, 0.3), (P.LIP['stem'], P.LIP['z'], 3, 0.3), (P.RIDGE['x'], 0, 5, 0.6)]
    maps = []
    for k, (nm, L) in enumerate(loads.items()):
        m, w = scaled(poly, cut, 0.9, near)
        for case in ('bolted only', nm):
            if case == 'bolted only' and k:
                continue
            m.fext[:] = 0
            if case == nm:
                push_nodes(m, np.array(L['points']))
            ok, u = bolted(m, P.HEAD_Z)
            big, *two = peak(m, u, w, lambda x, z: (abs(x - P.SCREW_X) < 6.5) & ((z > 6) | (z < 1)))
            lab = f'{L["force"]:.0f} N on the finger' if case == nm else 'no grip force'
            for sign, (v, at) in zip(('tension', 'compression'), two):
                note('shell', case, f'largest {sign}, {lab}, bolt {PRELOAD:.0f} N', v, 'MPa', SHORT if case.startswith('pull') else HELD, f'at x {at[0]:.1f}, z {at[1]:.1f}, solved {ok}')
            if case == nm:
                note('shell', case, 'top of the shell moves back by', u[2 * np.argmax(m.X[:, 1])], 'mm')
                maps.append((m, u, big, f'{CASES[nm][3]}, {L["force"]:.0f} N grip', None))
    picture(maps, 'larger of tension and compression, MPa', 12, 'Hard shell under the forces of the soft finger. Movement drawn 20 times larger. Simulated.', 'stress_shell.png', scale=20, high=5.4)


def hard(**p):
    p = p or doe_hard.PICK
    poly, ref = doe_hard.outline(**p), doe_hard.beam(**p)
    near = [(doe_hard.PAD + p['t_mid'], p['hg'], 6, 0.6), (doe_hard.PAD + p['depth'], doe_hard.FOOT_T, 5, 0.5), (doe_hard.PAD, doe_hard.FOOT_T, 5, 0.6)]
    maps = []
    for case, z0, sign in (('50 N at the tip', doe_hard.Z_LOAD, 1), ('50 N in the middle', 36.0, 1), ('50 N at the tip, from behind', doe_hard.Z_LOAD, -1)):
        m, w = scaled(poly, doe_hard.cut, 1.0, near)
        for load in (0.0, sign * doe_hard.LOAD):
            m.fext[:] = 0
            face = np.flatnonzero((m.X[:, 0] < doe_hard.PAD + 0.05) & (abs(m.X[:, 1] - z0) < 4))
            m.fext[2 * face] += load / len(face)
            ok, u = bolted(m, doe_hard.FOOT_T)
            i = face[np.argmin(abs(m.X[face, 1] - z0))]
            if load == 0:
                rest = u[2 * i]
        big, *two = peak(m, u, w, lambda x, z: ((abs(x - P.SCREW_X) < 6.5) & (z < 10)) | ((abs(z - z0) < 5) & (x < doe_hard.PAD + 1)))
        note('hard', case, 'deflection at the load, bolted on the seat', abs(u[2 * i] - rest), 'mm', info=f'solved {ok}')
        for name, (v, at) in zip(('tension', 'compression'), two):
            note('hard', case, f'largest {name}', v, 'MPa', doe_hard.HELD, f'at x {at[0]:.1f}, z {at[1]:.1f}')
        if z0 == doe_hard.Z_LOAD and sign > 0:
            note('hard', case, 'deflection, beam theory, foot held', ref['tip'], 'mm')
            note('hard', case, 'largest stress, beam theory', max(ref['front'], ref['rear']), 'MPa', doe_hard.HELD)
        maps.append((m, u, big, case, None))
    picture(maps, 'larger of tension and compression, MPa', 12, 'Hard finger, PET-CF. Movement drawn 5 times larger. Simulated.', 'stress_hard.png', scale=5)


if __name__ == '__main__':
    os.makedirs(FIG, exist_ok=True)
    part = sys.argv[1] if len(sys.argv) > 1 else 'foot'
    t0 = time.time()
    globals()[part]()
    store(part)
    print('%.0f s' % (time.time() - t0))
