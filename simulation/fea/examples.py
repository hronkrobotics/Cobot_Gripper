"""Worked examples. Two take a real part of the final hands, the others use simple shapes made here. Copy the nearest one for a new part.

    python examples.py motor_plate | knuckle | bonded | screwed | sweep_bracket
The loads show the tool. The strength of the final parts is calculated in mechanical/link/arm_fem.py, mechanical/link/fem_body.py, mechanical/rail/fem_jaw.py and mechanical/rail/fem_body.py.
"""
import importlib.util
import os
import sys

from build123d import Axis, Box as Block, Cylinder, Pos, fillet

from fea import *                                                    # noqa: F401,F403
from geometry import MECH
from sweep import grid, sweep


def numbers(hand):
    """params.py of a hand, so that the places of screws and pins follow the CAD"""
    folder = os.path.join(MECH, hand)
    spec = importlib.util.spec_from_file_location('params_of_' + hand, os.path.join(folder, 'params.py'))
    P = importlib.util.module_from_spec(spec)
    sys.path.insert(0, folder)
    spec.loader.exec_module(P)
    sys.path.remove(folder)
    return P


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Block(x1 - x0, y1 - y0, z1 - z0)


def rod(x, y, z0, z1, r):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(r, z1 - z0)


def motor_plate():
    """one machined plate of OLGA Rail, two load cases, held at the washers of its four screws"""
    P = numbers('rail')
    m = Model('Motor Plate of OLGA Rail, torque and shock')
    m.add('Motor Plate', 'rail/parts_drive.py:Motor Plate', '6061')
    for x, y in P.MP_SCREWS:
        m.fix(Ring('z', at=(x, y), on=P.M_RING, r=(1.8, 3.0)), name=f'washer at {x:g}, {y:g}')
    motor = Ring('z', at=(0, 0), on=P.M_RING, r=(19.4, 22.0))        # the motor stands on this ring, inside its three screws
    m.remote(motor, point=(0, 0, P.M_RING), M=(0, 0, 7000), case='torque 7 Nm', name='motor torque')
    m.remote(motor, point=(0, 0, P.M_RING - 22), F=(0, -0.262 * 9.81 * 10, 0), case='shock 10 g', name='motor weight x 10')
    return m.run()


def knuckle():
    """printed part of OLGA Link with layers, short and held load"""
    P, out = numbers('link'), []
    c = (P.T_PAD, -P.H_SEAT)                                         # the two pins that carry the finger seat
    for load, F in (('short', 100), ('held', 70)):
        m = Model(f'Knuckle Seat of OLGA Link, {F} N {load}')
        m.add('Knuckle', 'link/parts_arm.py:Knuckle Seat', 'petcf', layers='y', load=load)
        for n, a in (('driver pin', c), ('follower pin', (c[0] + P.OFF[0], c[1] + P.OFF[1]))):
            m.cylinder(Cyl('y', at=a, r=2.52), radial=True, axial=n == 'driver pin', name=n)
        m.remote(Plane(z=0, side=1), point=(0, 0, 40), F=(F, 0, 0), name='grip at the pad')
        m.probe_face('finger seat', Plane(z=0, side=1))
        out.append(m.run(size=4.0, smallest=1.2, curvature=6, finer=.8, max_dof=300000))
    return out


def bonded():
    """two bodies with glue in the gap: a bar with a tenon 12 x 6 in the slot of a plate, 0.05 mm of glue on every side"""
    m = Model('Bar glued into a slot of a plate, 100 N sideways')
    m.add('Plate', block(-30, 30, -20, 20, 0, 8) - block(-6.05, 6.05, -3.05, 3.05, 2, 9), '6061')
    m.add('Bar', block(-6, 6, -3, 3, 2.05, 50), '6061')
    face = (Plane(x=6) | Plane(x=-6) | Plane(y=3) | Plane(y=-3) | Plane(z=2.05)) & Box(z=(None, 8.05))
    slot = Plane(x=6.05) | Plane(x=-6.05) | Plane(y=3.05) | Plane(y=-3.05) | Plane(z=2)
    m.tie(face.of('Bar'), slot.of('Plate'), gap=0.12, name='glue')
    m.fix(Plane(z=0), name='plate stands on its lower face')
    m.remote(Plane(z=50), point=(0, 0, 50), F=(100, 0, 0), name='push')
    return m.run(size=3)


def screwed():
    """angle on a plate: the bodies touch, but hold together only around the screws"""
    m = Model('Angle screwed to a plate with two M4, 50 N at its upper end')
    angle = block(-20, 20, 0, 25, 0, 4) + block(-20, 20, 0, 4, 0, 50)
    angle = fillet(angle.edges().filter_by(Axis.X).group_by(lambda e: abs(e.center().Y - 4) + abs(e.center().Z - 4))[0], 3)
    plate = block(-35, 35, -15, 40, -8, 0)
    for x in (-12, 12):
        angle, plate = angle - rod(x, 15, -1, 5, 2.2), plate - rod(x, 15, -9, 1, 1.65)
    m.add('Angle', angle, '6061')
    m.add('Plate', plate, '6061')
    m.screws('Angle', 'Plate', [Ring('z', at=(x, 15), on=0, r=(2.2, 3.5)) for x in (-12, 12)])
    m.fix(Plane(z=-8), name='plate stands on its lower face')
    m.remote(Plane(z=50), point=(0, 2, 50), F=(0, -50, 0), name='pull at the upper end')
    return m.run(size=3)


def bracket(T=4.0, R=3.0, quiet=False, max_dof=180000):
    """L bracket, T = thickness, R = radius of the inside corner. Clamped at the lower end, 50 N at the upper end"""
    m = Model(f'L bracket, {T:g} mm thick, corner radius {R:g}')
    b = block(0, 40, -12, 12, 0, T) + block(0, T, -12, 12, 0, 50)
    b = fillet(b.edges().filter_by(Axis.Y).group_by(lambda e: abs(e.center().X - T) + abs(e.center().Z - T))[0], R)
    m.add('Bracket', b, '6061')
    m.fix(Plane(x=40), name='clamped end')
    m.remote(Plane(z=50), point=(T / 2, 0, 50), F=(50, 0, 0), name='push')
    return m.run(quiet=quiet, max_dof=max_dof)


def sweep_bracket():
    sweep('bracket_thickness', lambda T, R: bracket(T, R, quiet=True, max_dof=110000), grid(T=(3, 4, 5, 6), R=(1.5, 4)),
          chart=dict(x='T', lines='R', y=['stress_MPa', 'stiffness_push', 'mass_g'], limit={'stress_MPa': 130}, title='L bracket, 50 N at the upper end',
                     labels=dict(T='thickness, mm', R='corner radius, mm', stiffness_push='stiffness at the upper end, N/mm', mass_g='mass, g')))


if __name__ == '__main__':
    for n in sys.argv[1:] or ['motor_plate']:
        q = globals()[n]()
        for r in q if isinstance(q, list) else [q] if q else []:
            r.show()
            r.save('example_' + r._name(None))
            print(r.picture('example_' + r._name(None)))
