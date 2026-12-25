"""Worked examples on real parts of this project. Copy the nearest one for a new part.

    python examples.py motor_plate | jaw | knuckle | joint | sweep_jaw
The loads are design guesses to show the tool. The strength report of the final parts has its own scripts.
"""
import sys

from fea import *                                                    # noqa: F401,F403
from sweep import grid, sweep


def motor_plate():
    """one machined plate, two load cases, four screws and two dowels"""
    m = Model('Motor plate, torque and shock')
    m.add('Motor Plate', 'common/core_parts.py:Motor Plate', '6061')
    for x, z in ((21, 21), (21, -21), (-21, 21), (-21, -21)):
        m.fix(Ring('y', at=(x, z), on=-32.5, r=(1.7, 2.75)), name=f'M3 head at {x}, {z}')
    motor = Rect('y', on=-32.5, x=(-26.9, 26.9), z=(-26.9, 26.9)) & Plane(y=-32.5)
    for x, z in ((21, 21), (21, -21), (-21, 21), (-21, -21)):
        motor = motor - Ring('y', at=(x, z), on=-32.5, r=3.2)
    m.remote(motor, point=(0, -32.5, 0), M=(0, 7000, 0), case='torque 7 Nm', name='motor torque')
    m.remote(motor, point=(0, -55, 0), F=(0, 0, -0.262 * 9.81 * 10), case='shock 10 g', name='motor weight x 10')
    return m.run(refine=[(Cyl('y', at=(21, 0), r=1.5), 0.6), (Cyl('y', at=(-21, 0), r=1.5), 0.6)])


def jaw(T=6.0, R=1.5, quiet=False, max_dof=180000):
    """two bodies bonded over a gap (tenon in its slot), rail blocks that let the jaw slide, rack that holds it. T = plate thickness, R = radius of the inside corner below the neck"""
    y0 = -9.5
    m = Model(f'Right jaw of the rail gripper, plate {T:g} mm, 125 N grip')
    par = {'params.PR': (y0, y0 + T)}
    src = 'rail/parts.py:'
    m.add('Plate', src + 'Jaw Plate Right', '6061', params=par, patch=[('parts', "(x1, P.NECK_Z[0], 1.5)", f"(x1, P.NECK_Z[0], {R})")])
    m.add('Seat', src + 'Finger Seat Right', '6061', params=par)
    slot = Plane(y=y0 - .05) | Plane(y=y0 + T + .05) | Plane(x=3.95) | Plane(x=26.05)
    tenon = Rect('y', on=y0, x=(4, 26), z=(97.5, 105.2)) | Rect('y', on=y0 + T, x=(4, 26), z=(97.5, 105.2)) | (Plane(x=4) & Box(z=(97.4, None))) | (Plane(x=26) & Box(z=(97.4, None)))
    m.tie(tenon.of('Plate'), slot.of('Seat'), gap=0.12, name='bonded tenon')
    for i, x in enumerate((-77, -41)):                                # MGN9C block: 20 mm wide, 28.9 long, screws 10 x 15
        m.fix(Rect('y', on=y0, x=(x - 14.4, x + 14.4), z=(72.5 - 10, 72.5 + 10)), name=f'rail block {i + 1}', free='x')
    k = 11 * 3.14159265                                              # rack middle from the motor axis, as in rail/params.py
    for x in (-35, 0, 34):
        m.fix(Ring('y', at=(-24 - k + x, 65 + 5.5), on=y0 + 3.2, r=(1.7, 2.75)), name=f'rack screw at {x}', free='yz')
    m.remote(Plane(z=105.5, side=1), point=(0, 0, 105.5 + 50), F=(125, 0, 0), name='grip at the pad')
    m.probe_face('finger seat', Plane(z=105.5, side=1))
    return m.run(size=4, quiet=quiet, max_dof=max_dof)


def knuckle():
    """printed part with layers, short and held load"""
    out = []
    for load, F in (('short', 100), ('held', 70)):
        m = Model(f'Printed knuckle of the first design, {F} N {load}')
        m.add('Knuckle', 'fusion/parts_link.py:Knuckle', 'petcf', layers='y', load=load)
        for n, a in (('driver pin', (23, -19)), ('follower pin', (45.484, -23.843))):
            m.cylinder(Cyl('y', at=a, r=2.6), radial=True, axial=n == 'driver pin', name=n)
        m.remote(Plane(z=0, side=1), point=(0, 0, 40), F=(F, 0, 0), name='grip at the pad')
        m.probe_face('finger seat', Plane(z=0, side=1))
        out.append(m.run())
    return out


def joint():
    """base plate on the robot plate: the bodies touch, but hold together only around the screws"""
    m = Model('Base plate screwed to the robot plate, 100 N sideways at the fingertip')
    m.add('Base Plate', 'rail/parts.py:Base Plate', '6061', holes=3.4)
    m.add('Robot Plate', 'common/core_parts.py:Robot Plate', '6061')
    m.screws('Base Plate', 'Robot Plate', [Ring('y', at=(x, 5), on=-19.5, r=(2.75, 4.0)) for x in (31, 42, -31, -42)])
    for x in (17.68, -17.68):
        for y in (17.68, -17.68):
            m.fix(Ring('z', at=(x, y), on=5, r=(3.3, 5.0)), name=f'M6 head at {x:g}, {y:g}')
    m.remote(Plane(y=-19.5, side=1) & Box(z=(20, None)), point=(0, 0, 167), F=(0, 100, 0), name='push at the fingertip')
    return m.run()


def sweep_jaw():
    sweep('jaw_plate_thickness', lambda T, R: jaw(T, R, quiet=True, max_dof=110000), grid(T=(5, 6, 8), R=(1.5, 4)),
          chart=dict(x='T', lines='R', y=['stress_MPa', 'stiffness_grip_at_the_pad', 'mass_g'], limit={'stress_MPa': 130}, title='Right jaw of the rail gripper, 125 N grip',
                     labels=dict(T='plate thickness, mm', R='corner radius, mm', stiffness_grip_at_the_pad='stiffness at the pad, N/mm', mass_g='mass of plate and seat, g')))


if __name__ == '__main__':
    for n in sys.argv[1:] or ['motor_plate']:
        q = globals()[n]()
        for r in q if isinstance(q, list) else [q] if q else []:
            r.show()
            r.save('example_' + r._name(None))
            print(r.picture('example_' + r._name(None)))
