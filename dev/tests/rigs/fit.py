"""Do the test helpers fit a hand? No CAD is changed.

    python fit.py rail           (or link or iris, or the full path of a folder with a table.py)
    python fit.py rail out.png   and draws a picture

Force block: between the fingers, while the hand opens from the size of the block to 60 mm more. The fingertips hang 20 mm below the nose of the lever. Nothing but the nose may touch the
right finger (finger 1 of OLGA Iris), or the lever does not turn 3 N into 1 N.
Indicator holder: in front of a hand with two fingers, at every opening, on the right and on the left finger. It does not fit OLGA Iris, that hand needs a bought magnetic stand beside it.
The camera and its bracket are left out: they come off for the test.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MECH = os.path.join(HERE, '..', '..', '..', 'mechanical')
sys.path[:0] = [os.path.join(MECH, 'common'), os.path.join(MECH, 'cadkit')]
import cadkit_local                                                    # noqa: E402,F401
import fx_local                                                        # noqa: E402
import numpy as np                                                     # noqa: E402
from asm import Asm                                                    # noqa: E402
from frames import at, matrix4, mul, rot_x, rot_y, rot_z               # noqa: E402

TOUCH = 5.0                                                            # the stylus touches this far below the end of the finger
HOLDER = ('Indicator Post', 'Indicator Arm', 'Dial Indicator')
WIDER = {2: {40: None, 75: 'Spacer 35', 120: 'Spacer 80'}, 3: {50: 'Round Half 50', 80: 'Round Half 80'}}        # fingers: {size of the block: what hangs over its wall}


def rig(names):
    sys.path.insert(0, HERE)
    import rig_parts as R
    out = {}
    for n in names:
        getattr(R, n.lower().replace(' ', '_'))()
        v, t = fx_local.REG[n].tessellate(0.05, 0.3)
        v, back = np.unique(np.array([[p.X, p.Y, p.Z] for p in v]).round(4), axis=0, return_inverse=True)
        t = back.reshape(-1)[np.array(t)]
        out[n] = v, t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
    return R, out


def moved(s, f):
    return s.transform(np.array(matrix4(f))[:3])


def block(A, R, parts, solids, solid, fingers, picture):
    """places the force block under the hand as in protocols/4_force.md. Returns how many openings have no room, or touch in the wrong place"""
    bad, first = 0, 'finR' if fingers == 2 else 'arm1'
    P_at = lambda o: [q for q in A.place(float(o)) if not q[2].lower().startswith(('camera', 'cam', 'd405', 'realsense'))]
    most = max(float(q) for q in A.T.OPENINGS)
    for d, name in WIDER[fingers].items():
        ends = {g: np.vstack([A.world_mesh(p, f)[0] for _, h, p, f, _ in P_at(d) if h == g]) for g in A.T.groups(float(d)) if g.startswith(first[:3])}
        tip = max(v[:, 2].max() for v in ends.values())
        end = ends[first][ends[first][:, 2] > tip - 30]                # the finger itself, without the arm behind it
        mid = (end.min(0) + end.max(0)) / 2
        turn = 0.0 if fingers == 2 else math.degrees(math.atan2(mid[1], mid[0]))
        put = mul(at(0, 0, tip + R.PAD_Z - 20), rot_z(turn), rot_x(180), at(d / 2, 0, 0))
        mine = {n: moved(solids[n], put) for n in ('Force Base', 'Force Lever', name) if n}
        # the first finger half a millimeter further in: only the nose may be in the way
        low = [(mine['Force Lever'] ^ moved(solid(p), f)) for _, g, p, f, _ in P_at(d - 1) if g == first]
        low = [tip + R.PAD_Z - 20 - q.bounding_box()[5] for q in low if q.volume() > .01]
        ok = bool(low) and min(low) > R.PAD_Z - 7
        bad += not ok
        print(f'block of {d:3d} mm' + (f', finger 1 {turn:.1f} degrees from the side with the USB flap' if fingers == 3 else '') + (': it touches the nose of the lever only' if ok else f': TOUCHES THE LEVER {min(low, default=0):.0f} mm over the table, not at the nose ({R.PAD_Z:.0f} mm)'))
        for o in (d, d + 10, d + 20, d + 40, d + 60):
            if o > most:
                continue
            P, room = P_at(o + .2), []
            for _, g, p, f, _ in P:
                q = moved(solid(p), f)
                for n, s in mine.items():
                    meant = g in ends and (g == first) == (n == 'Force Lever')
                    gap = s.min_gap(q, 30.0)
                    if not meant or gap == 0 and (s ^ q).volume() > 1:
                        room.append((gap, n, f'{p} ({g})'))
            r = min(room)
            bad += r[0] < .5
            print(f'   {o:3d} mm open: smallest room {r[0]:.1f} mm ({r[1]} <> {r[2]})' + ('   HITS' if r[0] < .5 else ''))
            if picture and o == d == min(WIDER[fingers]):
                for n in mine:
                    A.meshes[n] = parts[n]
                    A.T.PARTS[n] = dict(kind='printed', mat='petcf', col={'Force Base': (.17, .17, .19), 'Force Lever': (.94, .50, .16)}.get(n, (.35, .55, .85)))
                down = rot_x(180)                                      # fingers down, as on the bench stand
                A.render(os.path.abspath(picture), view='1,-1.3,.3', open=o, w=1000, h=1250, items=[(i, g, p, mul(down, f), st) for i, g, p, f, st in P + [(0, 'rig', n, put, 0) for n in mine]])
    print(f'{A.T.NAME}: ' + ('the force block fits' if not bad else f'the force block has {bad} bad places'))
    return bad


def main(a):
    if not a:
        sys.exit(__doc__)
    if not os.path.exists(os.path.join(MECH, a[0], 'table.py')):
        sys.exit(f'ERROR: there is no table.py in {os.path.normpath(os.path.join(MECH, a[0]))}')
    sys.path[:] = [q for q in sys.path if os.path.abspath(q or '.') != HERE]      # rigs/ has a table.py of its own
    A = Asm(a[0])
    fingers = 3 if 'arm3' in A.T.groups(float(A.T.OPENINGS[0])) else 2
    R, parts = rig((*HOLDER, 'Force Base', 'Force Lever', *(n for n in WIDER[fingers].values() if n)))
    man = {}

    def solid(p):
        if p not in man:
            man[p] = A.closed(*A.mesh(p)) or __import__('manifold3d').Manifold.hull_points(A.mesh(p)[0].astype(np.float32))
        return man[p]
    solids = {n: A.closed(*q) for n, q in parts.items()}
    if None in solids.values():
        sys.exit('ERROR: mesh with holes: ' + ', '.join(n for n, q in solids.items() if q is None))
    wrong = block(A, R, parts, solids, solid, fingers, a[1] if len(a) > 1 and fingers == 3 else None)
    if fingers == 3:
        return 1 if wrong else 0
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
    return 1 if seen or missed or wrong else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
