"""Owner DRIVE: bought parts of the drive that common/step does not have, made with the shared generator. Writes step/<name>.step in this folder"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'common'))
import bought_fasteners as bf                                                                         # noqa: E402
from build123d import Compound, export_step                                                           # noqa: E402

for n in ('dowel_8x24', 'dowel_8x12', 'dowel_5x36', 'dowel_5x10', 'm2.5x5_csk', 'standoff_m4_8', 'shim_5x7x0.5'):
    export_step(Compound(label=n, children=list(bf.make(n))), os.path.join(HERE, 'step', n + '.step'))
    print(n)
export_step(Compound(label='nut_m5_flange', children=bf.flange_nut(5)), os.path.join(HERE, 'step', 'nut_m5_flange.step'))
