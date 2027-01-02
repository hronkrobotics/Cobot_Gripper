"""Can OLGA Iris be put together? Pushes the parts along the way they go in and looks for overlaps on the way.   python ways.py
bearings and stop pads into the crown, lower bearings and sectors into the body, the crown onto it, the motor unit up through the foot, the arms down through the crown"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../cadkit'))
from asm import Asm, matrix4                                           # noqa: E402

A = Asm('iris')
T = A.T
import params as D                                                     # noqa: E402

_man = {}


def man(part):
    if part not in _man:
        m = A.closed(*A.mesh(part))
        if m is None:
            raise RuntimeError('mesh of %s is not closed' % part)
        _man[part] = m
    return _man[part]


def way(name, moving, still, o, direction, steps):
    """moving and still: functions of (group, part, height of its origin). direction = where the moving parts come from. Returns the worst overlap of every pair that is not meant"""
    P = A.place(o)
    at = lambda f: np.array(matrix4(f))[:3]
    S = [(p, man(p).transform(at(f))) for _, g, p, f, s in P if still(g, p, f[0][2])]
    M = [(p, man(p).transform(at(f))) for _, g, p, f, s in P if moving(g, p, f[0][2])]
    if not S or not M:
        raise RuntimeError(name + ': nothing to move or nothing in the way, a part has a new name')
    bad = {}
    for t in steps:
        d = [q * t for q in direction]
        for p, m in M:
            n = m.translate(d)
            b = np.array(n.bounding_box())
            for q, k in S:
                c = np.array(k.bounding_box())
                if (b[:3] < c[3:]).all() and (b[3:] > c[:3]).all():
                    x = n ^ k
                    v = 0.0 if x.is_empty() else x.volume()
                    if v > .5 and not (t < .01 and A.why(p, q)):
                        e = bad.setdefault((p, q), [0.0, 0.0])
                        if v > e[0]:
                            e[:] = [v, t]
    print('%s: %d parts move past %d parts, %d places%s' % (name, len(M), len(S), len(steps), '' if bad else ', free'))
    for (p, q), (v, t) in sorted(bad.items(), key=lambda r: -r[1][0]):
        print('   HITS  %s <> %s: %.1f mm3, %.0f mm before the end' % (p, q, v, t))
    return bad


if __name__ == '__main__':
    rest = D.opening(D.PHI0)                                           # the sectors rest 2.5 degrees after this, the teeth then find their way
    up = lambda n: [1.5 * i for i in range(n)]
    PIVOT = ('Sector', 'standoff_m6_60', 'm6x12_csk')                  # the lower half of a pivot, as one piece
    arm = lambda g, p, z: p in ('Arm', 'Finger Sleeve') or p == 'standoff_m6_60' and z > D.ARM_Z[0]
    low = lambda g, p, z: p == 'Sector' or p in PIVOT[1:] and z < D.SEC_Z[0]
    unit = lambda g, p, z: p in ('ak45_10', 'Motor Plate', 'Hub', 'pinion_m15_18_b12', 'plug_iris') or p == 'm2.5x8_csk'
    bad = way('upper bearings into the crown, from the seam', lambda g, p, z: p == 'b6805', lambda g, p, z: p == 'Crown', rest, (0, 0, -1), up(20))
    bad |= way('stop pads into the crown, after the bearings', lambda g, p, z: p == 'Stop Pad', lambda g, p, z: p in ('Crown', 'b6805'), rest, (0, 0, -1), up(14))
    bad |= way('lower bearings into the body', lambda g, p, z: p in ('b6802', 'wave_washer_24'), lambda g, p, z: p == 'Body', rest, (0, 0, 1), up(20))
    bad |= way('sectors into the body', low, lambda g, p, z: p in ('Body', 'b6802', 'wave_washer_24'), rest, (0, 0, 1), up(30))
    bad |= way('crown onto the body', lambda g, p, z: p in ('Crown', 'b6805', 'Stop Pad'), lambda g, p, z: p == 'Body' or low(g, p, z), rest, (0, 0, 1), up(16))
    bad |= way('motor unit from below', unit, lambda g, p, z: p in ('Body', 'Crown', 'b6802', 'b6805', 'insert_m3', 'Foot Strip') or low(g, p, z), rest, (0, 0, -1), up(60))
    for o in (3, 150):
        bad |= way('arms from above at %d mm' % o, arm, lambda g, p, z: p in ('Body', 'Crown', 'b6805') or low(g, p, z), o, (0, 0, 1), up(24))
    sys.exit(bool(bad))
