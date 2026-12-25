"""Bought parts of OLGA Rail that are not in common/step. Run once, writes step/*.step:  python bought_rail.py
Owner RAIL DRIVE. Sizes from maker pages opened 2026-12-25, see bought_rail_names.py. Frames like common/bought_fasteners.py and common/bought_motion.py."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(M, 'common'), os.path.join(M, 'cadkit')]
import bought_fasteners as bf                               # noqa: E402
import bought_motion as bm                                  # noqa: E402
import params as P                                          # noqa: E402
from build123d import Cylinder, Pos, Rot                    # noqa: E402

S = os.path.join(HERE, 'step')



def rack():
    """JLCMC option ZD for module 1: 3.5 through, 6.5 x 3.5 deep, on half the pitch height (5.5 from the back). The heads sit in the -Y side"""
    r = bm.rack(1.0, P.RACK_L, 10.0, 12.0, 11.0)[0]
    for x in P.RACK_HOLES:
        r = r - Pos(x - P.RACK_X, 0, -5.5) * Rot(90, 0, 0) * Cylinder(1.75, 12) - Pos(x - P.RACK_X, -5 + 1.75 - .5, -5.5) * Rot(90, 0, 0) * Cylinder(3.25, 4.5)
    return bm.tag(bm.one(r), 'Rack m1 x 78, three counterbored M3 holes', bm.OXIDE)


def spring(k, length, per):
    """close wound extension spring, drawn stretched as a turned stack of rings with the true outer and inner diameter (a true coil has too many faces).
    Axis Z, from 0 to length. per = distance of two rings"""
    q = P.SPR[k]
    ro, d = q['od'] / 2, q['d']
    n = round(length / per)
    p, web = length / n, ro - d / 2
    a, b = d * .21, d * .5                                                    # eight-sided wire
    pts = [(web - .12, 0.0)]
    for i in range(n):
        z = (i + .5) * p
        pts += [(web - .12, z - b), (ro - d + .0, z - a), (ro - d + .0, z + a), (web - .12, z + b)]
    pts += [(web - .12, length), (web + .12, length)]
    for i in range(n - 1, -1, -1):
        z = (i + .5) * p
        pts += [(web + .12, z + b), (ro, z + a), (ro, z - a), (web + .12, z - b)]
    pts += [(web + .12, 0.0)]
    return bm.tag(bm.one(bf.turned(pts)), 'Extension spring 9664' + k, bm.STEEL)


def main():
    for n in ('m2.5x6_csk', 'm2.5x8_csk', 'm3x12_csk', 'm3x20_csk', 'shim_3x6x0.1'):
        bm.save(n, bf.make(n), S)
    bm.save('rack_m1_78', [rack()], S)
    bm.save('spring_k44', [spring('K44', P.SPR_L, 2.1)], S)
    bm.save('spring_k17', [spring('K17', P.SPR_L - 2 * P.PLUG['l1'], 1.4)], S)


if __name__ == '__main__':
    main()
