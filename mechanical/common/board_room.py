"""How high may a part on the OLGA board be? Measures the free height above the board in all three grippers, straight from their CAD tables.

    python board_room.py            writes electrical/olga_board/design/room.csv and a picture beside it, prints a coarse map
    python board_room.py --print    prints the map only

room.csv: one line per 1 x 1 mm cell. x, y from the middle of the board (component side up, +x = USB edge, +y = the edge under the cam of OLGA Link),
link, rail, iris = free height above the upper face in mm (40 = 40 or more, 0 = the body is there), free = the smallest one.
Every cell holds the lowest height found inside it at all openings, moving parts included. Keep 0.8 mm away from it.
The board, its own screws, cables and plugs are left out."""
import csv
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(REPO, 'electrical', 'olga_board', 'design')
HX, HY, TOP = 40, 32, 40.0                       # area around the middle of the board, largest height that is looked at
FINE = 0.5
HANDS = {'link': 'OLGA Link', 'rail': 'OLGA Rail', 'iris': 'OLGA Iris'}
SKIP = ('Board', 'm2x6_plastic', 'plug_', 'ak45_plug', 'cable', 'olga_brake_resistor')


def one(gripper):
    """free height on a 0.5 mm grid, run in its own process because every gripper has its own module called table"""
    sys.path.insert(0, os.path.join(REPO, 'mechanical', 'cadkit'))
    import asm
    import shapely
    import trimesh
    A = asm.Asm(gripper)
    import olga_shared as S
    f = [c for c in A.T.CH if c[1] == 'Board'][0][2]
    by, zt, turned = f[0][1], S.BOARD_TOP, f[1][0] < 0
    xs, ys = np.arange(-HX, HX + .01, FINE), np.arange(-HY, HY + .01, FINE)
    H = np.full((len(ys), len(xs)), TOP)
    for o in A.T.OPENINGS:
        for _, grp, part, fr, _ in A.place(float(o)):
            if any(part.lower().startswith(q.lower()) for q in SKIP):
                continue
            v, t = A.world_mesh(part, fr)
            if v[:, 2].min() > zt + TOP or v[:, 2].max() < zt + .05:
                continue
            tri = v[t]
            lo, hi = tri.min(1), tri.max(1)
            near = (hi[:, 2] > zt + .05) & (lo[:, 2] < zt + TOP) & (hi[:, 0] > -HX - 1) & (lo[:, 0] < HX + 1) & (hi[:, 1] > by - HY - 1) & (lo[:, 1] < by + HY + 1)
            for a, b, c in tri[near]:
                d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
                if abs(d) < 1e-9:                                      # upright triangle: points along its edges
                    for q0, q1 in ((a, b), (b, c), (c, a)):
                        q = q0 + np.linspace(0, 1, max(2, int(np.linalg.norm(q1 - q0) / .25)))[:, None] * (q1 - q0)
                        q = q[q[:, 2] >= zt]
                        i, j = np.rint((q[:, 0] + HX) / FINE).astype(int), np.rint((q[:, 1] - by + HY) / FINE).astype(int)
                        k = (i >= 0) & (i < len(xs)) & (j >= 0) & (j < len(ys))
                        np.minimum.at(H, (j[k], i[k]), q[k, 2] - zt)
                    continue
                x0, x1, y0, y1 = min(a[0], b[0], c[0]), max(a[0], b[0], c[0]), min(a[1], b[1], c[1]) - by, max(a[1], b[1], c[1]) - by
                i0, i1, j0, j1 = np.searchsorted(xs, x0), np.searchsorted(xs, x1, 'right'), np.searchsorted(ys, y0), np.searchsorted(ys, y1, 'right')
                if i0 >= i1 or j0 >= j1:
                    continue
                X, Y = np.meshgrid(xs[i0:i1], ys[j0:j1] + by)
                l1 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / d
                l2 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / d
                z = l1 * a[2] + l2 * b[2] + (1 - l1 - l2) * c[2] - zt
                ok = (l1 > -1e-6) & (l2 > -1e-6) & (l1 + l2 < 1 + 1e-6) & (z > -.05)
                H[j0:j1, i0:i1] = np.where(ok, np.minimum(H[j0:j1, i0:i1], np.maximum(z, 0)), H[j0:j1, i0:i1])
            if v[:, 2].min() < zt + .3:                                # the part stands beside or on the board: no room at all there
                s = trimesh.Trimesh(v, t, process=True).section(plane_origin=(0, 0, zt + .3), plane_normal=(0, 0, 1))
                if s is not None:
                    p, _ = s.to_2D(to_2D=np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, -zt - .3], [0, 0, 0, 1.0]]))
                    X, Y = np.meshgrid(xs, ys + by)
                    for q in p.polygons_full:
                        H[shapely.contains_xy(q, X, Y)] = 0
    return H[::-1, ::-1] if turned else H


def coarse(H):
    """lowest value of each 1 mm cell, border of the neighbours included"""
    n = int(1 / FINE)
    ny, nx = 2 * HY, 2 * HX
    return np.array([[H[j * n:(j + 1) * n + 1, i * n:(i + 1) * n + 1].min() for i in range(nx)] for j in range(ny)])


def main():
    if len(sys.argv) > 2 and sys.argv[1] == '--one':
        np.save(sys.argv[3], one(sys.argv[2]))
        return
    import subprocess
    import tempfile
    d = tempfile.mkdtemp()
    run = {g: subprocess.Popen([sys.executable, os.path.abspath(__file__), '--one', g, os.path.join(d, g + '.npy')], stdout=subprocess.DEVNULL) for g in HANDS}
    for g, p in run.items():
        if p.wait():
            raise SystemExit(f'{g}: its table does not load')
    C = {g: coarse(np.load(os.path.join(d, g + '.npy'))) for g in run}
    F = np.minimum.reduce(list(C.values()))
    print('free height above the board, all grippers together, lowest value of 3 x 2 mm, x from left to right, y from top to bottom')
    for j in range(2 * HY - 2, -1, -2):
        print('%4d  ' % (j - HY + 1) + ' '.join('%2d' % F[j:j + 2, i:i + 3].min() for i in range(2, 2 * HX - 3, 3)))
    print('   x  ' + ' '.join('%2d' % abs(i - HX + 1.5) for i in range(2, 2 * HX - 3, 3)))
    if '--print' in sys.argv:
        return
    with open(os.path.join(OUT, 'room.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['x', 'y', *HANDS, 'free'])
        for j in range(2 * HY):
            for i in range(2 * HX):
                w.writerow([i - HX + .5, j - HY + .5, *(round(float(q[j, i]), 1) for q in (*C.values(), F))])
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 4, figsize=(25, 5.6))
    for a, (n, q) in zip(ax, (*((HANDS[g], C[g]) for g in HANDS), ('all three', F))):
        m = a.imshow(q, origin='lower', extent=(-HX, HX, -HY, HY), vmin=0, vmax=20, cmap='viridis')
        a.add_patch(plt.Rectangle((-35, -25), 70, 50, fill=False, ec='w', lw=1.5))
        k = a.contour(np.arange(2 * HX) - HX + .5, np.arange(2 * HY) - HY + .5, q, levels=[4, 9, 12.5, 17], colors='w', linewidths=.8)
        a.clabel(k, fontsize=7)
        a.set_title(f'Free height above the board, mm: {n}')
    fig.colorbar(m, ax=ax, shrink=.8)
    fig.savefig(os.path.join(OUT, 'room.png'), dpi=90, bbox_inches='tight')
    print('written:', os.path.join(OUT, 'room.csv'))


if __name__ == '__main__':
    main()
