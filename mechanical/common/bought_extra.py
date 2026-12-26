"""Extra bought parts of the final hands. Writes step/<name>.step.  python bought_extra.py [names]
    pinion_m1_24_b12   JLCMC CCLD-C2E1-CJ-1.0-24-B10-A-P12: module 1, 24 teeth, 10 wide, bore 12 H7. Origin as in bought_motion: axis Z, face z = 0, tooth space on +X
    m8x12_low, dowel_8x16   from the tables of bought_fasteners.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)


def _motion(name, solids):
    import bought_motion as bm
    bm.save(name, solids)


def pinion_m1_24_b12():
    import bought_motion as bm
    _motion('pinion_m1_24_b12', bm.pinion(1.0, 24, 10.0, 12.0, name='Pinion CCLD-C2E1-CJ-1.0-24-B10-A-P12'))


def _fast(name):
    def go():
        import bought_fasteners as bf
        bf.write(name)
    return go


PARTS = {'pinion_m1_24_b12': pinion_m1_24_b12}
PARTS.update({n: _fast(n) for n in ('m8x12_low', 'dowel_8x16')})

if __name__ == '__main__':
    for n in sys.argv[1:] or PARTS:
        PARTS[n]()
