"""Strength of the body of OLGA Link, owner BODY: both shells and the motor plate together. Calculated, not tested. Uses simulation/fea.

    python fem_body.py loads [opening]          forces on the pivots and on the cam from statics (rigid parts, no friction)
    python fem_body.py body [opening] [held]    finite elements, results in link/shots/fem_*.json and .png.   body 110 one200: 200 N on the finger that is alone

Cases: grip = 100 N at both pads. one = one finger alone pushes 100 N outward (part off centre). front / rear = 50 N sideways at one fingertip.
Model: the shells are joined at the two shoulder screws and by their posts in the sockets (crush ribs, no play), the motor plate at its three screws, the foot is held by
the four M4 in the Foot Strips: aluminium, glued into the shells (epoxy on the flat side only), the front pair in the Front Shell, the rear pair in the Back Shell. The lip along the parting line and the rear door are left out: the real body is a little stiffer."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '../../simulation/fea'), os.path.join(HERE, '../common'), os.path.join(HERE, '../cadkit')]
import numpy as np                                                     # noqa: E402
import params as D                                                     # noqa: E402
import params_body as P                                                # noqa: E402
import calc                                                            # noqa: E402

SPAN = 2 * D.BRG_F
SHOTS = os.path.join(HERE, 'shots')


def finger(o, side, F=(0.0, 0.0), h=31.0, spring=True):
    """one finger (side 1 = right, -1 = left) at opening o, force F = (outward, up) of the part on the pad, h above the finger seat.
    Returns the forces of the arms on the pivots A and B of the shell and of the roller on the cam, (outward, up)"""
    th = D.theta(o)
    u, v = (np.array(q) for q in D.dirs(th))
    a, b = np.array(D.A), np.array(D.B)
    p1, p2 = a + D.R * v, b + D.R * v
    r = np.array(D.roller(th))
    n = np.array(calc.groove(min(o, 139.0), side)['n']) * (side, 1)       # push of the groove on the roller, mirrored to the right side
    pad = np.array([o / 2, D.seat_z(o) + h])
    fs = D.spring_force(th) if spring else 0.0
    cross = lambda q, f: q[0] * f[1] - q[1] * f[0]
    M, R = np.zeros((9, 9)), np.zeros(9)                                # unknown: A, B (shell on arm), P1, P2 (knuckle on arm), roller force
    ex, ez = np.array([1.0, 0]), np.array([0, 1.0])

    def put(row, col, f, q, s=1.0):
        M[row, col] += s * f[0]; M[row + 1, col] += s * f[1]; M[row + 2, col] += s * cross(q, f)

    for k, e in enumerate((ex, ez)):
        put(0, 0 + k, e, a); put(0, 4 + k, e, p1)                           # inner arm
        put(3, 2 + k, e, b); put(3, 6 + k, e, p2)                           # outer arm
        put(6, 4 + k, e, p1, -1); put(6, 6 + k, e, p2, -1)                   # knuckle with finger
    put(0, 8, n, r)
    lo = np.array(D.pt(th, *D.SPR_OUT, o=D.B)); q0, q1, ln = D.spring_line(th)
    d = (q0 * u + q1 * v) / ln
    for row, s, q in ((0, 1, lo + ln * d), (3, -1, lo)):                    # spring: inner arm up, outer arm down
        f = s * fs * d
        R[row:row + 3] -= (f[0], f[1], cross(q, f))
    R[6:9] -= (F[0], F[1], cross(pad, F))
    x = np.linalg.solve(M, R)
    return -x[0:2], -x[2:4], -x[8] * n, r


def loads(o, right=100.0, left=100.0):
    """forces (x, z) in the world: {(side, pivot, 'front' or 'rear'): force}, and force and moment (about the motor axis) of the cam on the motor plate"""
    out, F, T = {}, np.zeros(2), 0.0
    for side, pad in ((1, right), (-1, left)):
        fa, fb, q, r = finger(o, side, (pad, 0.0))
        w = np.array((side, 1.0))
        lift = -D.ROLL_Y / SPAN * q                                      # the roller works in front of the middle: more on the front bearing
        for k, f, y in (('A', fa / 2 + lift, 'front'), ('A', fa / 2 - lift, 'rear'), ('B', fb / 2, 'front'), ('B', fb / 2, 'rear')):
            out[side, k, y] = f * w
        qw, x, z = q * w, side * r[0], r[1] - D.MZ
        F += qw
        T += z * qw[0] - x * qw[1]
    return out, F, T


def side_push(o, F):
    """push F along +Y at the tip of the right finger: (x, z) on the front bearings of A and B, the rear ones get the opposite"""
    x, z = o / 2, D.seat_z(o) + 62.0
    mx, mz = (D.A[0] + D.B[0]) / 2, (D.A[1] + D.B[1]) / 2
    return np.array([(x - mx), (z - mz)]) * F / SPAN / 2


NO_LIP = [('parts_body', "    lip(p, y0 - t['y'], y0 + .5, JOIN", "    (lambda *a: 0)(p, y0 - t['y'], y0 + .5, JOIN"), ('parts_body', "    lip(p, y0 - t['y'] - g, y0 + 1, CUT", "    (lambda *a: 0)(p, y0 - t['y'] - g, y0 + 1, CUT"),
          ('parts_body', "    S.usb_window(p, P.BOARD_Y)", "    pass"), ('parts_body', "    p.fillet(p.rim('y', face), small, 'Outside edge, small round', must=False)", "    pass"),
          ('parts_body', "        p.ext('xz', [circle(x + (P.POST_R + .5)", "        0 and p.ext('xz', [circle(x + (P.POST_R + .5)"), ('parts_body', "    p.word('OLGA', (0, P.YF, P.WORD_Z), '+y', P.WORD_H)", "    pass"),
          ('parts_body', "    p.cut('xz', rounded(P.door(-.55)), door_y - .1", "    0 and p.cut('xz', rounded(P.door(-.55)), door_y - .1")]


def body(o=0.0, load='short', grip=100.0, push=50.0, name=None, tied=True, one=None, **run):
    """one = force on the finger that is alone, else the same as grip"""
    from fea import Box, Cyl, Model, Plane, Ring
    import olga_shared as S
    m = Model(f'Body of OLGA Link, opening {o:g} mm, {load}')
    m.add('Back Shell', 'link/parts_body.py:Back Shell', 'petcf', layers='y', load=load, patch=NO_LIP, holes=3.5)
    m.add('Front Shell', 'link/parts_body.py:Front Shell', 'petcf', layers='y', load=load, patch=NO_LIP, holes=3.5)
    m.add('Motor Plate', 'link/parts_drive.py:Motor Plate', '6061', holes=3.5)
    m.screws('Back Shell', 'Front Shell', [Ring('y', at=p, on=P.Y0, r=(P.POST_R + .2, P.POST_R + 1.5)) for p in P.SHOULDER])
    if tied:                                                            # the posts sit without play in their sockets
        for i, p in enumerate(P.SHOULDER):
            m.tie(Cyl('y', at=p, r=P.POST_R, span=(P.POST_Y, P.Y0)).of('Front Shell'), Cyl('y', at=p, r=P.POST_R + .15).of('Back Shell'), gap=0.25, name=f'post {i + 1}')
    m.screws('Back Shell', 'Motor Plate', [Ring('y', at=p, on=D.YR, r=(2.2, 4.4)) for p in P.LUGS])
    from build123d import Plane as BP
    import geometry
    strip = {(f[0][0] > 0, f[0][1] > 0): BP(origin=f[0], x_dir=f[1], z_dir=f[3]).location for _, _, f, _ in S.foot_strips()[1]}
    x_in = S.FOOT_X - S.STRIP['t']
    for s in (1, -1):
        n = 'right' if s > 0 else 'left'
        for y, part, nm in ((S.SIDE_Y[0], 'Front Shell', 'front '), (S.SIDE_Y[1], 'Back Shell', 'rear ')):       # each shell has its own pair of side screws
            st = 'Strip ' + nm + n
            m.add(st, strip[s > 0, y > 0] * geometry.solid('common/olga_shared_parts.py:Foot Strip'), '6061')
            m.tie(Plane(x=s * x_in).of(st), Plane(x=s * (x_in - S.STRIP['glue'])).of(part), gap=.22, name='epoxy ' + nm + n)
            z, r = S.SIDE_Z + S.SIDE_UP, S.SIDE_HEAD / 2 + .05                 # held at the cone of the screw head
            m.fix(Box(x=sorted((s * (x_in + .7), s * (S.FOOT_X - .06))), y=(y - r, y + r), z=(z - r, z + r)).of(st), 'M4 ' + nm + n)
            m.spring(Plane(z=S.LEDGE_Z).of(part) & Box(x=sorted((s * 30, s * 39))), (0, 0, 20000), name='robot plate ' + nm + n)
    where = {'front': (P.CF, P.CF + P.BRG_D), 'rear': (P.CB - P.BRG_D, P.CB)}
    piv = {'A': D.A, 'B': D.B}
    for case, r, l in (('grip', grip, grip), ('one', one or grip, 0.0)):
        q, F, T = loads(o, r, l)
        for (s, k, y), f in q.items():
            m.bearing(Cyl('y', at=(s * piv[k][0], piv[k][1]), r=P.BRG_R, span=where[y]), (f[0], 0, f[1]), case=case, name=f'{case} {k} {y} {s}')
        m.remote(Plane(y=D.YR + D.MP_T).of('Motor Plate'), point=(0, D.ROLL_Y, D.MZ), F=(F[0], 0, F[1]), M=(0, T, 0), case=case, name=case + ', motor')
    g = side_push(o, push)
    for case, sg, y, on in (('front', 1, 'front', P.CF + P.BRG_D), ('rear', -1, 'rear', P.CB - P.BRG_D)):
        for k, (x, z) in piv.items():
            for yy, t in (('front', 1), ('rear', -1)):
                f = sg * t * g
                m.bearing(Cyl('y', at=(x, z), r=P.BRG_R, span=where[yy]), (f[0], 0, f[1]), case=case, name=f'{case} {k} {yy}')
            m.force(Plane(y=on) & Box(x=(x - 8.2, x + 8.2), z=(z - 8.2, z + 8.2)), (0, sg * push / 2, 0), case=case, name=f'{case} {k} push')
    for k, (x, z) in piv.items():
        for y, yy in (('front', P.CF), ('rear', P.CB)):
            m.probe(f'{k} {y}', (x + 9.4, yy, z + 1.0))
    r = m.run(**run)
    r.show()
    n = name or f'fem_body_{o:g}{"_held" if load == "held" else ""}'
    r.save(n, folder=SHOTS)
    print(r.picture(n, folder=SHOTS))
    return r


if __name__ == '__main__':
    a = sys.argv[1:] or ['loads']
    num = [float(x) for x in a[1:] if x.replace('.', '').isdigit()]
    if a[0] == 'loads':
        for o in num or (0, 35, 70, 105, 134):
            for r, l in ((100, 100), (100, 0)):
                q, F, T = loads(o, r, l)
                print(f'open {o:4g}, pads {r}/{l} N: cam {F.round()} N, {T / 1000:5.2f} N m |', ' '.join(f'{k}{y[0]}{"R" if s > 0 else "L"} {f[0]:.0f},{f[1]:.0f}' for (s, k, y), f in q.items()))
            print('      50 N at the tip along Y:', side_push(o, 50.0).round(), 'N on each pivot')
    else:
        held, alone = 'held' in a, next((float(x[3:]) for x in a if x.startswith('one')), None)
        body(*num[:1], one=alone, name=f'fem_body_{num[0]:g}_one{alone:g}' if alone else None, load='held' if held else 'short', grip=70.0 if held else 100.0, push=20.0 if held else 50.0, size=4.0, smallest=1.3, curvature=5, meshes=1 if '1' in a else 2, finer=0.85, max_dof=560000)
