"""Bought parts only the body of OLGA Rail uses, owner RAIL BODY. Run once: writes step/plug_rail.step step/m3x40_csk.step and step/tie_stop.step"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '../common'), os.path.join(HERE, '../cadkit')]
import bought_drive as bd                                              # noqa: E402
import bought_fasteners as bf                                          # noqa: E402
from build123d import Compound, export_step                            # noqa: E402


def save(n, parts):
    export_step(Compound(label=n, children=parts), os.path.join(HERE, 'step', n + '.step'))
    print(n, len(parts))


save('m3x40_csk', bf.make('m3x40_csk'))
save('plug_rail', bd.ak45_plug(bend=(0, -1), sleeve=4.0, bend_r=6.0, tail=5.0))     # 12 mm out, 6 mm bend (twice the wire), then down to the board
# cable tie round the cable alone, axis Z = cable, lock toward -x. Loop 5.3 inside, band 2.5 x 1.1, lock 4.6 x 4.4 x 5
from build123d import Box, Cylinder, Pos                               # noqa: E402
t = Cylinder(2.65 + 1.1, 2.5) + Pos(-5.0, 0, 0) * Box(4.4, 5.0, 4.6) - Cylinder(2.65, 9)
t.label = 'Cable tie'
save('tie_stop', [t.solids()[0]])

# the tie in the saddle: axis Z = cable, x = world x, y = down. It runs under the cable and through the tunnel of the saddle
import math                                                            # noqa: E402
import params_body as P                                                # noqa: E402
from build123d import Polyline, extrude, make_face, offset             # noqa: E402
a, b = P.SADDLE['x'][0] - P.CABLE[0] - .15, P.SADDLE['x'][1] - P.CABLE[0] + .15
h = 2.65 + 1.4 + .2
ring = [(2.65 * math.cos(math.radians(q)), 2.65 * math.sin(math.radians(q))) for q in range(0, 111, 10)]
inner = make_face(Polyline(*ring, (a, 2.0), (a, -h), (b, -h), (2.65, -1.2), close=True))
t = extrude(offset(inner, 1.1) - inner, 1.25, both=True) + Pos(0, 2.65 + 2.2, 0) * Box(5.0, 4.0, 4.6)
t = t.solids()[0]
t.label = 'Cable tie'
save('tie_saddle', [t])

save('nut_m3', bf.make('m3_nut'))                                      # ISO 4032, hexagon, axis Z, lower face at 0
