"""Does the indicator holder fit in front of a gripper? Checks post and arm against every part of its table, at every opening, on the right and on the left finger.
No CAD is changed.

    python fit.py rail           (or link, core_demo, or the full path of a folder with a table.py)
    python fit.py rail out.png   and draws a picture at the middle opening

The camera and its bracket are left out: they come off for the test.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MECH = os.path.join(HERE, '..', '..', 'mechanical')
sys.path[:0] = [os.path.join(MECH, 'common'), os.path.join(MECH, 'cadkit')]
import cadkit_local                                                    # noqa: E402,F401
import fx_local                                                        # noqa: E402
import numpy as np                                                     # noqa: E402
from asm import Asm                                                    # noqa: E402
from frames import at, matrix4, mul, rot_y                             # noqa: E402

TOUCH = 5.0                                                            # the stylus touches this far below the end of the finger


def rig():
    sys.path.insert(0, HERE)
    import rig_parts as R
    R.indicator_post(); R.indicator_arm(); R.dial_indicator()
    out = {}
    for n in ('Indicator Post', 'Indicator Arm', 'Dial Indicator'):
        v, t = fx_local.REG[n].tessellate(0.05, 0.3)
        v, back = np.unique(np.array([[p.X, p.Y, p.Z] for p in v]).round(4), axis=0, return_inverse=True)
        t = back.reshape(-1)[np.array(t)]
        out[n] = v, t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
    return R, out


def main(a):
    if not a:
        sys.exit(__doc__)
    if not os.path.exists(os.path.join(MECH, a[0], 'table.py')):
        sys.exit(f'ERROR: there is no table.py in {os.path.normpath(os.path.join(MECH, a[0]))}')
    sys.path[:] = [q for q in sys.path if os.path.abspath(q or '.') != HERE]      # rigs/ has a table.py of its own
    A = Asm(a[0])
    R, parts = rig()
    man = {}

    def solid(p):
        if p not in man:
            man[p] = A.closed(*A.mesh(p)) or __import__('manifold3d').Manifold.hull_points(A.mesh(p)[0].astype(np.float32))
        return man[p]
    solids = {n: A.closed(*q) for n, q in parts.items()}
    if None in solids.values():
        sys.exit('ERROR: mesh with holes: ' + ', '.join(n for n, q in solids.items() if q is None))
    T, seen, missed = A.T, {}, 0
    ops = [float(q) for q in T.OPENINGS]
    first = next(iter(T.groups(ops[0])))
    for o in ops:
        P = [q for q in A.place(o) if not q[2].lower().startswith(('camera', 'cam', 'd405', 'realsense'))]
        ends = [A.world_mesh(p, f)[0] for _, g, p, f, _ in P if g != first]
        if not ends:
            sys.exit(f'{T.NAME}: this table has no moving parts, so no fingertip to reach')
        tip = max(v[:, 2].max() for v in ends)
        near = np.vstack([v[v[:, 2] > tip - 12] for v in ends])
        for side, name in ((1, 'right'), (-1, 'left')):
            back = (side * near[:, 0]).max()                          # outside of this finger near its end
            z, x = tip - TOUCH, back + 27.0
            screw = next((q for q in (z - R.ARM_UP, z + R.ARM_UP) if R.SLOT_Z[0] <= q <= R.SLOT_Z[1]), None)
            ok = screw is not None and R.ARM_SLOT[0] <= x <= R.ARM_SLOT[1]
            missed += not ok
            print(f'opening {o:4.0f} {name:5s}: fingertip z {tip:6.1f}, outside of the finger x {side * back:6.1f}   ' + (
                f'reached, clamp screw at z {screw:.0f}' if ok else 'NOT REACHED: ' + ('height' if screw is None else 'arm too short')))
            turn = at() if side > 0 else rot_y(180)
            place = {'Indicator Post': at(), 'Indicator Arm': mul(at(side * x, 0, z), turn), 'Dial Indicator': mul(at(side * x, R.STEM_Y, z), turn)}
            for n, f in place.items():
                s = solids[n].transform(np.array(matrix4(f))[:3])
                b = s.bounding_box()
                for _, _, p, g, _ in P:
                    q = solid(p).transform(np.array(matrix4(g))[:3])
                    c = q.bounding_box()
                    if any(b[i] > c[i + 3] or c[i] > b[i + 3] for i in range(3)):
                        continue
                    vol = (s ^ q).volume()
                    if vol > (30 if n == 'Dial Indicator' else 1):    # the tip is pressed in 3 mm, drawn inside the finger
                        e = seen.setdefault((n, p), [0, []])
                        e[0] = max(e[0], vol)
                        e[1].append(f'{o:g} {name}')
            if len(a) > 1 and side > 0 and o == ops[len(ops) // 2]:
                for n in place:
                    A.meshes[n] = parts[n]
                    T.PARTS[n] = dict(kind='printed', mat='petcf', col=(.94, .50, .16) if n == 'Indicator Arm' else (.35, .55, .85) if n == 'Indicator Post' else (.7, .72, .75))
                A.render(os.path.abspath(a[1]), open=o, items=P + [(0, 'rig', n, f, 0) for n, f in place.items()])
    for (n, p), (v, o) in sorted(seen.items(), key=lambda q: -q[1][0]):
        print(f'   HITS  {n} <> {p}: {v:.0f} mm3 at opening {", ".join(o)}')
    print(f'{T.NAME}: ' + ('the holder fits' if not seen and not missed else f'{len(seen)} overlaps, {missed} places not reached'))
    return 1 if seen or missed else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
