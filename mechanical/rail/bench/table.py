"""Printed bench tools of OLGA Rail, side by side on a table. Part scripts: ../tools.py. They do not belong to the hand: not in its mass, not in its parts list.
    python cadkit/printing.py <absolute path of this folder>       print plates in bench/print"""
import os
import sys

sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from frames import I, at                                               # noqa: E402
import gdt_rail_printed                                                # noqa: E402

NAME, DOC = 'bench', 'OLGA Rail bench tools'
OPENINGS = (0,)
JOINTS, LINKS, DRIVE = [], [], None
_t = lambda f, **k: dict(make='tools.' + f, kind='printed', mat='petcf', bom='print it: PETCF', **k)
PARTS = {'Rack Gauge': _t('rack_gauge', up='z'), 'Spring Stretcher': _t('spring_stretcher', up='z', walls=4), 'Length Bar': _t('length_bar', up='z')}
DRAW = dict(gdt_rail_printed.GDT_BENCH)                                # inspection sheets
CH = [('body', 'Rack Gauge', at(10, -30, 0), 1), ('body', 'Spring Stretcher', at(0, 15, 0), 1), ('body', 'Length Bar', at(0, 45, 0), 1)]
FITS = []


def groups(o):
    return {'body': I}
