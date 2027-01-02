"""Can it be put together? Pushes the motor unit of OLGA Iris up into the finished body, and the arms down into the crown, and looks for overlaps on the way.   python ways.py"""
import fnmatch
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


def way(name, moving, still, o, direction, steps, turn=None):
    """moving and still: functions of (group, part, step). direction = where the moving parts come from. Returns the worst overlap of every pair that is not meant"""
    P = A.place(o)
    at = lambda f: np.array(matrix4(f))[:3]
    S = [(p, man(p).transform(at(f))) for _, g, p, f, s in P if still(g, p, s)]
    M = [(p, man(p).transform(at(f))) for _, g, p, f, s in P if moving(g, p, s)]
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
    print('%s: %d parts move past %d parts, %d places' % (name, len(M), len(S), len(steps)))
    for (p, q), (v, t) in sorted(bad.items(), key=lambda r: -r[1][0]):
        print('   HITS  %s <> %s: %.1f mm3, %.0f mm before the end' % (p, q, v, t))
    return bad


if __name__ == '__main__':
    rest = D.opening(D.PHI0)                                           # the sectors rest 2.5 degrees after this, the teeth then find their way
    unit = lambda g, p, s: s == T.UNIT
    bad = way('motor unit from below', unit, lambda g, p, s: s < T.MOTOR_IN and s != T.UNIT and not p.startswith(('Stop Pad', 'spring')), rest, (0, 0, -1), [1.5 * i for i in range(0, 60)])
    arm = lambda g, p, s: s in (T.FINGERS, T.ARMS_ON) and p != 'm6x12_csk'
    for o in (3, 150):
        bad |= way('arms from above at %d mm' % o, arm, lambda g, p, s: s <= T.MOTOR_IN and p != 'm6x12_csk', o, (0, 0, 1), [1.5 * i for i in range(0, 24)])
    sys.exit(bool(bad))
