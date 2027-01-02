"""The gripper that this process works with: first design, OLGA Link, OLGA Rail or OLGA Iris (common.GRIPPER, set by common.select)"""
import numpy as np

import common
from common import MM

_made = {}


class Two:
    """two fingers that close along x of the tool: what the planner asks every hand"""
    KEYS, COUNT = 'rl', 2                                                # right at +x, left at -x
    PUSH = ((0, .012), (1, .0165))                                       # closed hand: (fingers one behind the other or side by side, way from its middle to the front of the fingers)

    def dirs(self, w):
        """where the fingers stand, seen from the middle of the hand: one unit vector (x, y of the tool) for each finger at opening w"""
        return np.array([[1.0, 0], [-1.0, 0]])

    def grip_frame(self, w):
        """rotation from the tool to the frame of the grip, whose x axis points to the first finger"""
        return np.eye(3)


class First(Two):
    """the first design, see first_kin.py, first_model.py and first_drive.py"""
    PAD_W, W_MAX, MAX, WIDTH_TOL = .0265, .132, .140, .0015
    LOW, PADS = ('foot_', 'blade_', 'tip_', 'pad_', 'knuckle_'), ('pad_',)
    ALL = LOW + ('link_', 'flink_', 'body_')
    name, title = 'first_design', 'First design'

    def __init__(self):
        import first_kin as K
        self.K, self.PAD_H = K, (K.P.FINGER_L - .5) * MM
        self.cfg = common.load('first_design')

    def tip_z(self, w):
        return self.K.tip_z(w)

    def dip(self, w, more=.016):
        return 0.0                                                       # as in the published runs of the first design

    def joints(self, w):
        s = self.K.rack_of_opening(w)
        th = self.K.theta_of_rack(s)
        out = {'rack': s}
        for n in 'rl':
            out |= {f'driver_{n}': th, f'follower_{n}': th, f'knuckle_{n}': -th, f'flex_{n}': 0.0}
        return out

    def mjcf(self, parts):
        import first_model
        return first_model.gripper(self.cfg, parts=parts)

    def drive(self, m, d):
        from first_drive import Firmware, ScrewDrive
        dr = ScrewDrive(m, d, self.cfg)
        return dr, Firmware(dr, self.cfg)

    @staticmethod
    def force(q):
        return q['thrust']


def hand(name=None):
    name = name or common.GRIPPER
    if name not in _made:
        if name == 'first_design':
            _made[name] = First()
        else:
            from olga_model import Hand
            _made[name] = Hand(name)
    return _made[name]
