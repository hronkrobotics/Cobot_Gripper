"""Bought parts that only OLGA Iris uses, drawn from datasheets, not the makers' files. Run once: writes step/*.step.   python make_step.py [name ...]"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '../common'), os.path.join(HERE, '../cadkit')]
import bought_drive as bd                                              # noqa: E402
import bought_fasteners as bf                                          # noqa: E402
import bought_motion as bm                                             # noqa: E402
import params as D                                                     # noqa: E402
from build123d import Color, Compound, Edge, Face, Shell, Solid, Vector, export_step      # noqa: E402

STEEL = Color(.62, .63, .65)


def save(n, parts):
    export_step(Compound(label=n, children=parts), os.path.join(HERE, 'step', n + '.step'))
    b = Compound(children=parts).bounding_box()
    print(n, len(parts), 'solids', [round(q, 2) for q in (b.min.X, b.min.Y, b.min.Z, b.max.X, b.max.Y, b.max.Z)])


def tag(s, name, color=STEEL):
    s.label, s.color = name, color
    return s


def spring():
    """torsion spring in two pieces, both stand at their place in the hand. low: lower leg and coils, in a frame at the pivot, x outward. up: last coil and upper leg, in the arm frame.
    So the picture stays right while an arm turns, and the joints stay simple"""
    k = D.SPRING
    d, r = k['d'], (k['od'] - k['d']) / 2
    z0, z1 = D.LOW_BRG[1] + d / 2 + .05, D.SPR_TOP - d / 2 - .05
    a, leg = math.radians(D.LEG_LOW), k['leg']
    n = k['coils']
    p0 = (r * math.cos(a), r * math.sin(a))
    t = (math.sin(a), -math.cos(a))                                    # the leg runs clockwise
    zt = z1 - d - .1
    coil = [(r * math.cos(a + 2 * math.pi * i / 16), r * math.sin(a + 2 * math.pi * i / 16), z0 + (zt - z0) * i / (16 * n)) for i in range(int(16 * n) + 1)]
    low = [(p0[0] + t[0] * leg * i / 6, p0[1] + t[1] * leg * i / 6, z0) for i in range(6, 0, -1)]
    lo = tag(bd._sweep(bd._spline(low + coil), d), 'Torsion spring, coils and lower leg')
    (x, y), b = D.leg_up()
    a, b = math.atan2(y, x), math.radians(b)
    turn = [(r * math.cos(a - math.radians(q)), r * math.sin(a - math.radians(q)), z1) for q in [22.5 * i for i in range(15, 0, -1)]]
    bar = [(x + math.cos(b) * leg * i / 6, y + math.sin(b) * leg * i / 6, z1) for i in range(7)]
    up = tag(bd._sweep(bd._spline(turn + bar), d), 'Torsion spring, last turn and upper leg')
    save('spring_low', [lo])
    save('spring_up', [up])


def pinion():
    save('pinion_m15_18_b12', bm.pinion(m=1.5, z=18, width=15.0, bore=12.0, name='Pinion m1.5 z18'))


def bearing():
    save('b6802', bm.bearing(d=15, D=24, B=5, r=.3, nb=14, bd=2.381, di=17.0, Do=22.0, name='6802-2RS'))


def washer():
    """wave washer, three waves, drawn at its working height: its crests touch at z = 0 and z = h. First choice: Smalley SSB-0095, free 3.56 high"""
    ro, ri, t, h = 23.8 / 2, 17.5 / 2, .35, D.LOW_BRG[0] - D.LEDGE     # McMaster 9714K17, its thickness is not in the table: .35 assumed
    amp = (h - t) / 2
    N = 48
    curve = lambda r, z: Edge.make_spline([Vector(r * math.cos(2 * math.pi * i / N), r * math.sin(2 * math.pi * i / N), z + amp * math.cos(6 * math.pi * i / N)) for i in range(N)], periodic=True)
    lo, hi = h / 2 - t / 2, h / 2 + t / 2
    e = [curve(ro, lo), curve(ri, lo), curve(ro, hi), curve(ri, hi)]
    f = [Face.make_surface_from_curves(e[0], e[1]), Face.make_surface_from_curves(e[2], e[3]), Face.make_surface_from_curves(e[0], e[2]), Face.make_surface_from_curves(e[1], e[3])]
    s = Solid(Shell(f))
    if s.volume < 0:
        s = Solid(s.wrapped.Reversed())
    save('wave_washer_24', [tag(s, 'Wave washer 24')])


def screws():
    for n in ('m4x35_csk', 'm6x12_csk', 'standoff_m6_60'):
        save(n, bf.make(n))
    save('plug_iris', bd.ak45_plug(bend=(0, -1), sleeve=4.0, bend_r=6.0, tail=5.0))


ALL = dict(spring=spring, pinion=pinion, bearing=bearing, washer=washer, screws=screws)
if __name__ == '__main__':
    for q in sys.argv[1:] or ALL:
        ALL[q]()
