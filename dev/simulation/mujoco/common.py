"""Shared paths, settings and small helpers. Lengths are metres here, millimetres in the config files."""
import json
import math
import os
import struct
import sys
from pathlib import Path

import mujoco
import numpy as np

mujoco.set_mju_user_warning(lambda msg: print('MuJoCo:', msg, file=sys.stderr))      # else MuJoCo writes a log file into the current folder
sys.dont_write_bytecode = True                      # leave no cache files in the design folder
ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
ASSETS, MODEL = ROOT / 'assets', ROOT / 'model'
CONFIG = Path(os.environ.get('PICK_CONFIG', ROOT / 'config'))         # another config folder, for side studies
GRIPPER = os.environ.get('PICK_GRIPPER', 'link')                      # first_design, link, rail, or another name that from_cad.py wrote
BIN = os.environ.get('PICK_BIN', 'shallow')                           # what the parts lie in: shallow, deep or tray
TITLE = dict(first_design='First design', link='OLGA Link', rail='OLGA Rail', iris='OLGA Iris')
TOP = 'results'                                                         # or results_quick. Changed by select(), like the next one
RESULTS = ROOT / TOP / GRIPPER / BIN

MM = 1e-3
G = 9.81
RAD = math.pi / 180


OPTION = '''<option timestep=".001" integrator="implicitfast" cone="elliptic" impratio="50" iterations="60" ccd_iterations="100" tolerance="1e-9" gravity="0 0 -9.81"/>
  <size memory="96M"/>'''


def select(gripper=None, bin_=None, top=None):
    """choose gripper, bin and the folder of the results for this process, gripper and bin also for the ones it starts"""
    global GRIPPER, BIN, TOP, RESULTS
    GRIPPER, BIN, TOP = gripper or GRIPPER, bin_ or BIN, top or TOP
    os.environ['PICK_GRIPPER'], os.environ['PICK_BIN'] = GRIPPER, BIN
    RESULTS = folder(GRIPPER, BIN, TOP)
    return RESULTS


def folder(gripper, bin_, top='results'):
    """where the results of a gripper and a bin are kept"""
    return ROOT / top / gripper / bin_


def load(name):
    """read config/<name>.json"""
    return json.loads((CONFIG / f'{name}.json').read_text(encoding='utf-8'))


def fmt(*a):
    """numbers for an XML attribute"""
    out = []
    for x in a:
        out += [f'{float(v):.7g}' for v in np.ravel(x)]
    return ' '.join(out)


def write_stl(path, V, F):
    """binary STL, V in the unit wanted in the file"""
    V, F = np.asarray(V, float), np.asarray(F, int)
    T = V[F]
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    rec = np.zeros(len(F), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
    rec['n'], rec['v'] = n, T
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'wb') as f:
        f.write(b'made by dev/simulation/mujoco'.ljust(80, b' ') + struct.pack('<I', len(F)) + rec.tobytes())


def quat(R):
    """rotation matrix to (w, x, y, z)"""
    q = np.empty(4)
    t = np.trace(R)
    if t > 0:
        s = math.sqrt(t + 1) * 2
        q[:] = s / 4, (R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s, (R[1, 0] - R[0, 1]) / s
    else:
        i = int(np.argmax(np.diag(R)))
        j, k = (i + 1) % 3, (i + 2) % 3
        s = math.sqrt(max(1 + R[i, i] - R[j, j] - R[k, k], 1e-12)) * 2
        q[0] = (R[k, j] - R[j, k]) / s
        q[1 + i], q[1 + j], q[1 + k] = s / 4, (R[j, i] + R[i, j]) / s, (R[k, i] + R[i, k]) / s
    return q / np.linalg.norm(q)


def rot(axis, a):
    """rotation matrix about x, y or z"""
    c, s = math.cos(a), math.sin(a)
    return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]],
                     'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis])


def rotvec(R):
    """rotation vector (rad) of a rotation matrix"""
    q = quat(R)
    if q[0] < 0:
        q = -q
    n = np.linalg.norm(q[1:])
    return np.zeros(3) if n < 1e-12 else q[1:] / n * 2 * math.atan2(n, q[0])


def from_rotvec(v):
    a = np.linalg.norm(v)
    if a < 1e-12:
        return np.eye(3)
    k = v / a
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
