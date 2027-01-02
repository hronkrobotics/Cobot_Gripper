"""Writes the STL files of the test helpers into rigs/stl/, already turned into their print direction, lying on z = 0.

    python make_stl.py                  all
    python make_stl.py "Bending Bar"    only this one
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MECH = os.path.join(HERE, '..', '..', '..', 'mechanical')
sys.path[:0] = [HERE, os.path.join(MECH, 'common'), os.path.join(MECH, 'cadkit')]
import cadkit_local                                                    # noqa: E402,F401
import fx_local                                                        # noqa: E402
import numpy as np                                                     # noqa: E402
import rig_parts                                                       # noqa: E402
import trimesh                                                         # noqa: E402

UP = {'+z': np.eye(3), '-z': np.diag([1.0, -1, -1]), '-y': np.array([[1.0, 0, 0], [0, 0, 1], [0, -1, 0]]), '+y': np.array([[1.0, 0, 0], [0, 0, -1], [0, 1, 0]]), '+x': np.array([[0, 0, -1.0], [0, 1, 0], [1, 0, 0]])}
# file name: (part, function, direction that points up on the printer, how many)
JOBS = {'Indicator Post': ('indicator_post', '-y', 1), 'Indicator Arm': ('indicator_arm', '-y', 1), 'Force Base': ('force_base', '+z', 1), 'Force Lever': ('force_lever', '+y', 1),
        'Spacer 35': ('spacer_35', '+y', 1), 'Spacer 80': ('spacer_80', '+y', 1), 'Torque Lever': ('torque_lever', '+z', 1),
        'Round Half 50': ('round_half_50', '-z', 1), 'Round Half 80': ('round_half_80', '-z', 1),
        **{f'Tube {d}': (f'tube_{d}', '+z', 2 if d in (25, 40, 55) else 1) for d in (20, 25, 40, 55, 60, 80, 100)},
        'Bending Bar': ('bending_bar', '+z', 10), 'Bending Bar upright': ('bending_bar', '+x', 10), 'Insert Block': ('insert_block', '+z', 8), 'Bearing Coupon': ('bearing_coupon', '+z', 5)}


def steep(m):
    """area in mm2 that hangs flatter than 45 degrees, without the first layer. Short bridges count too"""
    n, z = m.face_normals, m.triangles_center[:, 2]
    return float(m.area_faces[(n[:, 2] < -0.72) & (z > 0.3)].sum())


def main(names):
    os.makedirs(os.path.join(HERE, 'stl'), exist_ok=True)
    for bad in set(names) - set(JOBS):
        sys.exit(f'no part called {bad}. There are: {", ".join(JOBS)}')
    for n in names or JOBS:
        fn, up, k = JOBS[n]
        part = n.replace(' upright', '')
        fx_local.REG.pop(part, None)
        getattr(rig_parts, fn)()
        v, t = fx_local.REG[part].tessellate(0.03, 0.2)
        v, back = np.unique(np.array([[p.X, p.Y, p.Z] for p in v]).round(4), axis=0, return_inverse=True)
        t = back.reshape(-1)[np.array(t)]
        t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
        m = trimesh.Trimesh(v @ UP[up].T, t)
        m.apply_translation(-np.array([m.bounds.mean(0)[0], m.bounds.mean(0)[1], m.bounds[0][2]]))
        f = os.path.join(HERE, 'stl', n.replace(' ', '_') + '.stl')
        m.export(f)
        s = m.extents
        print(f"{'ok ' if m.is_watertight and max(s) <= 210 else 'BAD'} {n:20s} print {k:2d} x   {s[0]:5.0f} x {s[1]:4.0f} x {s[2]:4.0f} mm   {m.volume * 1.31e-3:5.0f} g solid   hanging {steep(m):4.0f} mm2")


if __name__ == '__main__':
    main(sys.argv[1:])
