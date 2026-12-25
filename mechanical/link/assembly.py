"""Can OLGA Link be put together in the planned order? Owner DRIVE. Every group is pulled out along a straight line, last step first, and must not hit what is already there.

    python assembly.py [opening ...]          default: 0, 40 and 140 (only the rim guard)

Order: 2 back shell with rear 688 | 3 robot cable with its ties into the empty shell | 4 motor and Motor Plate from the front, then the motor plug | 5 arms with pins and 695 on the bench, 6 knuckles and springs, then both arm sets from the front, springs LOCKED, hand at about 60 mm
7 cam from the front | 8 lever plates with roller and front pin, 3 x M4 each, then the covers (hook first, then swing in) | 9 front shell with front 688 | 10 rim guard from above | 11 board, 12 door: from the rear
Service: front shell off, right cover and right lever plate off, six motor screws out from the front (turn the cam by hand, the way hole comes to each of the three ring screws), rear door off, motor out to the rear."""
import fnmatch
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'cadkit'))
import asm                                                             # noqa: E402
import manifold3d as m3                                                # noqa: E402
import numpy as np                                                     # noqa: E402
from frames import matrix4                                             # noqa: E402

hit = lambda n, *q: any(fnmatch.fnmatch(n, k) for k in q)
COVER = ('Lever Cover *', 'm2.5x5_csk')
LATER = ('plug_link', 'olga_cable_tie')                                 # of step 3, after the motor sits
MOVES = [                                                              # name, step, which parts, direction, way, swing (degrees about a line at the hook) or None
    ('motor with Motor Plate', 3, lambda g, n: not hit(n, *LATER), (0, 1, 0), 75),
    ('motor plug without its soft wires, straight out of its socket', 3, lambda g, n: n == 'plug_link', None, 8),      # None: along its own axis, the contacts are 5.9 deep
    ('arm sets', 5, lambda g, n: True, (0, 1, 0), 75),
    ('cam', 6, lambda g, n: True, (0, 1, 0), 45),
    ('lever plates with rollers and front pins', 7, lambda g, n: not hit(n, *COVER, 'm4x10_csk'), (0, 1, 0), 45),
    ('M4 screws and a 4 mm wide driver', 7, lambda g, n: hit(n, 'm4x10_csk'), (0, 1, 0), 45),
    ('front shell with bearings', 8, lambda g, n: not hit(n, 'm3x50_csk'), (0, 1, 0), 50),
    ('service: motor out to the rear, cam and arms stay', 90, lambda g, n: n == 'ak45_10', (0, -1, 0), 75),
    ('rim guard (soft, open hand)', 9, lambda g, n: True, (0, 0, 1), 20),
]


def driver(A, man, d=3.6, off=False):
    """at which openings can a driver (d thick) reach the six motor screws from the front? Front shell off, covers, lever plates and cam in place. off: the right lever plate is taken off as well"""
    rod = m3.Manifold.cylinder(90, d / 2, d / 2, 24).rotate([-90, 0, 0])
    P0 = A.place(0)
    names = [i for i, g, n, f, s in P0 if n in ('m2.5x8_csk', 'm2.5x8_csk')]
    free = {i: [] for i in names}
    for o in range(-2, 144):
        P = A.place(o)
        Q = {i: f for i, g, n, f, s in P}
        ob = [man[n].transform(np.array(matrix4(f))[:3]) for i, g, n, f, s in P if 3 <= s <= 7 and not hit(n, 'm2.5x*_csk', 'ak45_10', 'Stop Strip', 'plug_link') and not (off and g == 'inR' and s == 7)]
        for i in names:
            x, y, z = Q[i][0]
            r = rod.translate([x, y + .3, z])
            b = np.array(r.bounding_box())
            near = [q for q in ob if np.all((b[:3] < (c := np.array(q.bounding_box()))[3:]) & (b[3:] > c[:3]))]
            if all((r ^ q).is_empty() or (r ^ q).volume() < .05 for q in near):
                free[i].append(o)
    print('driver to the motor screws, front shell off' + (', right lever plate off:' if off else ':'))
    for i in names:
        v = free[i]
        runs = [k for k in v if k - 1 not in v], [k for k in v if k + 1 not in v]
        x, _, z = P0[i][3][0]
        print('   ' + ('cam to motor' if P0[i][1] == 'cam' else 'motor to Motor Plate') + f' (x {x:.0f}, z {z:.0f} closed): free at openings ' + (', '.join(f'{a} to {b}' if a != b else f'{a}' for a, b in zip(*runs)) or 'NONE'))
    return sum(not v for v in free.values())


def main(ops):
    A = asm.Asm('link')
    man = {}
    for p in {c[1] for c in A.T.CH}:
        v, t = A.mesh(p)
        m = A.closed(v, t)
        man[p] = m if m is not None else m3.Manifold.hull_points(v.astype(np.float32))
    man['plug_link'] = man['plug_link'].trim_by_plane((0, 0, -1), -9.0)     # plug and sleeves are stiff, the wires behind them bend
    bad = 0
    for o in ops:
        P = [(g, n, f, 5 if s == 4 else s) for _, g, n, f, s in A.place(o)]
        M = [man[n].transform(np.array(matrix4(f))[:3]) for _, n, f, _ in P]
        for title, st, which, d, way in MOVES:
            if (st in (9, 90)) != (o > 100):                                    # the guard goes in between the open arms, everything else with the hand nearly closed
                continue
            mv = [k for k, (g, n, f, s) in enumerate(P) if (s == st or st == 90) and which(g, n)]
            ob = [k for k, (g, n, f, s) in enumerate(P) if k not in mv and 1 <= s <= st and not hit(n, 'Rear Door', *COVER) and (s < st or (st == 7 and hit(n, 'Lever Plate') and 'M4' in title) or ('plug' in title and s == 3 and n != 'olga_cable_tie')) and not hit(n, 'm4x10_csk') and n not in ('Hard Finger 62', 'TPU Pad 62')]
            if st == 9:
                ob = [k for k in ob if 'Front Shell' != P[k][1]] + [k for k in range(len(P)) if P[k][1] == 'Front Shell']
            if st == 90:                                                    # rear door, plug and the six motor screws are off
                ob = [k for k, (g, n, f, s) in enumerate(P) if k not in mv and not hit(n, 'Rear Door', 'plug_link', 'm2.5x8_csk', 'm2.5x10_csk', 'olga_robot_cable', 'Hard Finger 62', 'TPU Pad 62') and not (s == 11)]
            if d is None:
                d = next(f[3] for i, g, n, f, s in A.place(o) if n == 'plug_link')
            base, worst = {}, {}
            soft = 10.0 if st == 9 else 1.0                                # the guard is soft: it clicks past the two lips of 0.35
            for s in np.arange(0, way + .01, 1.5):
                for k in mv:
                    m = M[k].translate([q * s for q in d])
                    b = np.array(m.bounding_box())
                    for j in ob:
                        c = np.array(M[j].bounding_box())
                        if not np.all((b[:3] < c[3:]) & (b[3:] > c[:3])):
                            continue
                        q = m ^ M[j]
                        v = 0 if q.is_empty() else q.volume()
                        if s == 0:
                            base[k, j] = v
                        elif v > base.get((k, j), 0) + soft:
                            key = P[k][1], P[j][1]
                            if v > worst.get(key, (0, 0, 0))[0]:
                                worst[key] = (v, s, [round(x, 1) for x in q.bounding_box()])
            print(f'opening {o:g}, ' + (f'step {st}, ' if st < 90 else '') + f'{title}: {len(mv)} parts against {len(ob)}: ' + ('free' if not worst else 'BLOCKED'))
            for (a, b), (v, s, w) in sorted(worst.items(), key=lambda q: -q[1][0])[:6]:
                bad += 1
                print(f'      {a} hits {b}: {v:.1f} mm3 after {s:.0f} mm, at {w}')
    driver(A, man)
    bad += driver(A, man, off=True)
    print('every step is free' if not bad else f'{bad} hits')
    return bad


if __name__ == '__main__':
    sys.exit(bool(main([float(x) for x in sys.argv[1:]] or [0.0, 40.0, 140.0])))
