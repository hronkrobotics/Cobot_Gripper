"""Writes the STEP files of the bought parts that olga_shared.py needs and nobody had drawn. Run once: python olga_shared_steps.py"""
import math
import os
from build123d import Circle, Color, Compound, Edge, Plane, Pos, Rectangle, Vector, Wire, export_step, extrude, sweep

HERE = os.path.dirname(os.path.abspath(__file__))
BLACK = Color(.12, .12, .13)


def save(n, solids):
    for s in solids:
        s.label, s.color = s.label or n, s.color or BLACK
    export_step(Compound(label=n, children=list(solids)), os.path.join(HERE, 'step', n + '.step'))
    b = Compound(children=list(solids)).bounding_box()
    print(n, [round(v, 2) for v in (*b.min, *b.max)])


def robot_cable():
    """5.3 mm cable: origin at the middle of the hole on the outside face, +Y goes into the body. 28 straight inside, then the jacket ends. Outside it bends
    down toward the robot (-Z), radius 27 = 5 times its diameter, and is cut off 32 below"""
    R, y = 27.0, -4.0
    path = Wire([Edge.make_line((0, 28, 0), (0, y, 0)),
                 Edge.make_three_point_arc((0, y, 0), (0, y - R * math.sin(math.pi / 4), -R * (1 - math.cos(math.pi / 4))), (0, y - R, -R)),
                 Edge.make_line((0, y - R, -R), (0, y - R, -R - 32))])
    s = sweep(Plane(origin=(0, 28, 0), z_dir=(0, -1, 0)) * Circle(2.65), path=path).solids()[0]
    save('olga_robot_cable', [s])


def cable_tie():
    """tie 2.5 wide, pulled round cable and saddle. Axis Z = along the cable, origin = middle of the cable, the saddle lies toward +Y"""
    import sys
    sys.path[:0] = [HERE, os.path.join(HERE, '..', 'cadkit')]
    import cadkit_local                                                    # noqa: F401
    import fx_local as fx
    import olga_shared as S
    w, y1 = S.POST['w'] / 2 + .1, S.CABLE_D / 2 + 1.4 + .2
    p = fx.Part('tie')
    a = lambda d: fx.hull([(0, 0, S.CABLE_D / 2 + d), (w - .5, 1.2, .5 + d), (.5 - w, 1.2, .5 + d), (w - .5, y1 - .5, .5 + d), (.5 - w, y1 - .5, .5 + d)])
    p.ext('xy', a(1.0), -1.25, 1.25, fx.NEW, holes=[a(0.02)])
    p.ext('xy', fx.rect(w + .2, 1.4, w + 4.2, 5.4, .6), -2.3, 2.3, fx.JOIN)
    save('olga_cable_tie', p.shape.solids())


if __name__ == '__main__':
    robot_cable()
    cable_tie()
    import bought_fasteners as bf
    for n in ('m3x5_cap', 'm4x16_csk', 'm6x10_low'):
        save(n, bf.make(n))
