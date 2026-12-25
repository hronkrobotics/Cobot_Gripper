"""Bought parts only OLGA Link uses, owner BODY. Run once: writes step/plug_link.step and step/m3x50_csk.step"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '../common')]
import bought_drive as bd                                              # noqa: E402
import bought_fasteners as bf                                          # noqa: E402
from build123d import Compound, export_step                            # noqa: E402


def save(n, parts):
    export_step(Compound(label=n, children=parts), os.path.join(HERE, 'step', n + '.step'))
    print(n, len(parts))


save('m3x50_csk', bf.make('m3x50_csk'))
save('plug_link', bd.ak45_plug(bend=(0, 1), sleeve=5.0, bend_r=8.0, tail=3.5))      # 13 mm out, 8 mm bend, wires go to the front and then down
