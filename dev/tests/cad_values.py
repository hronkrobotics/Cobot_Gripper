"""Reads mass, centre of mass, height and width of the fingertips from the CAD of a gripper (its table.py), for test T07. update_expected.py uses it.

    python cad_values.py rail                  prints the values (also link, or the full path of a folder with a table.py)

Fingertips = every group that moves along X between the first and the last opening and reaches highest (z). The CAD stays untouched.
Optional field in table.py:  TIP_GROUPS = ('finR', 'finL')   names of the two finger groups, if this guess is wrong.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'mechanical', 'cadkit'))


def values(name):
    import numpy as np
    from asm import Asm
    A = Asm(name)
    ops = [float(o) for o in A.T.OPENINGS]
    boxes = {}
    for o in ops:
        for _, g, part, f, _ in A.place(o):
            v, _ = A.world_mesh(part, f)
            lo, hi = boxes.get((o, g), (np.full(3, 1e9), np.full(3, -1e9)))
            boxes[o, g] = np.minimum(lo, v.min(0)), np.maximum(hi, v.max(0))
    groups = sorted({g for _, g in boxes})
    first = next(iter(A.T.groups(ops[0])))
    tips = list(getattr(A.T, 'TIP_GROUPS', ()))
    if not tips:
        mv = [g for g in groups if g != first and (ops[0], g) in boxes and abs(sum(boxes[ops[-1], g]) - sum(boxes[ops[0], g]))[0] > 1]
        for side in (1, -1):                                          # highest group that moves to this side
            q = [g for g in mv if side * (sum(boxes[ops[-1], g]) - sum(boxes[ops[0], g]))[0] > 0]
            if q:
                tips.append(max(q, key=lambda g: boxes[ops[0], g][1][2]))
    # which way the motor turns when the hand opens, seen on its turning face (z axis of the motor part)
    face = next(f for _, name, f, _ in A.T.CH if name == 'ak45_10')
    axis, turn = np.array(face[3], float), None
    g0, g1 = A.T.groups(ops[0]), A.T.groups(ops[0] + 5)
    for k in ('pinion', 'cam'):
        if k in g0:
            a, b = (np.array(g[k][1:], float) for g in (g0, g1))
            turn = 'counterclockwise' if sum(np.cross(p, q) @ axis for p, q in zip(a, b)) > 0 else 'clockwise'
    m = A.mass(ops[0])
    rows = []
    for o in ops:
        lo = np.min([boxes[o, g][0] for g in groups], 0)
        hi = np.max([boxes[o, g][1] for g in groups], 0)
        rows.append(dict(opening=o, width=hi[0] - lo[0], depth=hi[1] - lo[1], tip=max(boxes[o, g][1][2] for g in tips) if tips else float('nan')))
    return dict(name=A.T.NAME, mass=m['TOTAL'][0], centre=m['TOTAL'][1], centre_open=A.mass(ops[-1])['TOTAL'][1], tips=tips, rows=rows, parts=len(A.T.CH), opens=turn)


def main(a):
    if not a:
        sys.exit(__doc__)
    folder = os.path.normpath(os.path.join(HERE, '..', '..', 'mechanical', a[0]))           # a full path stays as it is
    if not os.path.exists(os.path.join(folder, 'table.py')):
        sys.exit(f'ERROR: there is no table.py in {folder}')
    if a[1:]:
        sys.exit(__doc__)
    v = values(a[0])
    print(f"{v['name']}: {v['parts']} parts. Calculated from the CAD, not measured")
    print(f"mass {v['mass']:.0f} g, centre of mass closed {v['centre']} mm, open {v['centre_open']} mm (x, y, z from the robot face)")
    print(f"the motor turns {v['opens']} when the hand opens, seen on its turning face")
    print('fingertip groups:', ', '.join(v['tips']) or 'none found, set TIP_GROUPS in table.py')
    for r in v['rows']:
        print(f"   opening {r['opening']:5.0f}   fingertip height {r['tip']:6.1f}   width {r['width']:6.1f}   depth {r['depth']:6.1f} mm")


if __name__ == '__main__':
    main(sys.argv[1:])
