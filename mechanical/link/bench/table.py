"""Printed bench tools of OLGA Link, side by side on a table. Part scripts: ../tools.py. They do not belong to the hand: not in its mass, not in its parts list.
    python cadkit/printing.py <absolute path of this folder>       print plates in bench/print"""
import os
import sys

sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import gdt_link_printed                                                # noqa: E402
from frames import I, at, frame                                        # noqa: E402

NAME, DOC = 'bench', 'OLGA Link bench tools'
OPENINGS = (0,)
JOINTS, LINKS, DRIVE = [], [], None
_t = lambda f, **k: dict(make='tools.' + f, kind='printed', mat='petcf', bom='print it: PETCF', **k)
PARTS = {'Cam Trial': _t('cam_trial', up='y', support=True), 'Spring Block': _t('spring_block', up='z', fill=.4, walls=4), 'Hold Block': _t('hold_block', up='z', fill=.4, walls=4),
         'Arm Jig': _t('arm_jig', up='z', fill=.4, walls=4), 'Pin Gauge': _t('pin_gauge', up='z')}
CH = [('body', 'Cam Trial', ((0.0, 58.8, 30.0), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, -1.0, 0.0)), 1), ('body', 'Spring Block', at(-170, -20, 0), 1), ('body', 'Hold Block', at(-40, -80, 0), 1),
      ('body', 'Arm Jig', at(80, -40, 0), 1), ('body', 'Pin Gauge', at(-90, 20, 0), 1)]
FITS = []
DRAW = dict(gdt_link_printed.GDT_BENCH)                                # inspection sheets


def groups(o):
    return {'body': I}
