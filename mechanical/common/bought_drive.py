"""Bought drive parts, our own models drawn from datasheets: CubeMars AK45-10 and AK45-36, their power and CAN plug, coil springs.
Writes step/<name>.step. Lengths in mm, loads in N.
    python bought_drive.py list
    python bought_drive.py all
    python bought_drive.py ak45_10 spring_9664k27
    python bought_drive.py calc                    spring formulas against the catalogue values

Frames
    actuators   origin in the middle of the front face of the turning disc, +Z out of the actuator, plug toward -Y
    plug        origin in the mouth of the socket, +Z out of the actuator along the wires, +X toward the two CAN pins.
                PLUG_FRAME gives its place in the actuator frame (origin, x, y, z), as in cadkit/frames.py
    springs     axis Z, from z = 0 upward
"""
import math
import os
import sys

from build123d import (Align, Axis, Box, Circle, Color, Compound, Cone, Cylinder, Edge, Plane, Polyline, Pos, RectangleRounded, RegularPolygon, Rot,
                       Shape, Sphere, Vector, Wire, export_step, extrude, make_face, revolve)

HERE = os.path.dirname(os.path.abspath(__file__))
CC = (Align.CENTER, Align.CENTER, Align.MIN)
STEEL, ALU, BLACK, DARK, BRASS = Color(.62, .63, .65), Color(.80, .81, .83), Color(.12, .12, .13), Color(.30, .31, .33), Color(.80, .65, .30)
RED, WHITE, BLUE, GREY = Color(.75, .12, .10), Color(.92, .92, .90), Color(.12, .25, .65), Color(.45, .46, .48)


def tag(s, name, color):
    s.label, s.color = name, color
    return s


def cyl(r, z0, z1, x=0.0, y=0.0):
    return Pos(x, y, min(z0, z1)) * Cylinder(r, abs(z1 - z0), align=CC)


def cone(r0, z0, r1, z1, x=0.0, y=0.0):
    """radius r0 at z0, r1 at z1, z1 > z0"""
    return Pos(x, y, z0) * Cone(r0, r1, z1 - z0, align=CC)


def box(x0, y0, z0, x1, y1, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, min(z0, z1)) * Box(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), align=CC)


def polar(r, deg):
    return r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg))


def one(s):
    """the single solid of a boolean result"""
    q = s.solids()
    if len(q) != 1:
        raise RuntimeError(f'expected one solid, got {len(q)}')
    return q[0]


# ------------------------------------------------------------------ actuators
# Angles in degrees from +X toward +Y, plug at -90. 'use' True: free for our bolts. z: the face the depths count from.
# thread_to = depth from the 2D drawing. bolt = how far a screw may reach below that face (0.5 less than the drawing depth).
# clear = (diameter, depth) of the wider hole through the cover, measured in the maker STEP file.
# AK45-10 front and rear: the drawing says M2.5, 5 deep, and the STEP file shows 2.7 and 2.8 mm clearance holes through the 3.0 and 4.3 mm thick covers.
# So the thread starts behind the cover. Owner's decision (2026-12-25): the maker's CAD file is the reference, nothing has to be measured first.
# Front screws reach 4.2 to 4.7 (1.2 to 1.7 mm of thread, tighten to 0.25 N m, see design/SHARED_CORE.md). The rear holes carry no load.
# In the STEP file the disc holes go right through the 7.0 thick disc, so a screw that is too long comes out behind it.
# The maker says nothing about what lies behind the holes. Treat the drawing depth as the end.
HOLES = {
    'ak45_10': {
        'disc': dict(use=True, thread='M2.5', bc=27.0, z=0.0, at=(75, 195, 315), clear=None, thread_to=6.0, bolt=5.5, note='in the turning disc'),
        'front': dict(use=True, thread='M2.5', bc=47.5, z=-1.0, at=(15, 135, 255), clear=(2.7, 3.0), thread_to=5.0, bolt=4.5, note='in the fixed front ring'),
        'rear': dict(use=True, thread='M2.5', bc=47.0, z=-45.2, at=(45, 135, 225, 315), clear=(2.8, 4.3), thread_to=5.0, bolt=4.5, note='in the rear cover'),
        'disc small': dict(use=False, thread='plain 2.0', bc=24.4, z=0.0, at=(15, 135, 255), depth=1.6, note='1.6 deep, no thread named by the maker'),
        'front factory': dict(use=False, thread='M2.5 countersunk', bc=47.5, z=-1.0, at=(75, 195, 315), note='holds the front ring, leave it in'),
        'rear factory': dict(use=False, thread='M2 countersunk', bc=47.0, z=-45.2, at=(57.28, 122.72, 212.72, 327.28), note='holds the rear cover, leave it in'),
        'side factory': dict(use=False, thread='M2.5 countersunk', r=26.35, z=-8.0, at=(105, 225, 345), note='holds the front end in the shell, leave it in')},
    'ak45_36': {
        'disc': dict(use=True, thread='M3', bc=27.0, z=0.0, at=(30, 90, 150, 210, 270, 330), clear=None, thread_to=4.5, bolt=4.0, note='in the turning disc'),
        'pins': dict(use=True, thread='pin 4.0 (0/-0.01)', bc=24.0, z=0.0, at=(0, 120, 240), out=2.0, note='three pins, stand 2.0 proud of the disc, carry the torque'),
        'front': dict(use=True, thread='M3', bc=48.0, z=-1.0, at=(30, 90, 150, 210, 270, 330), clear=None, thread_to=4.0, bolt=3.5, note='in the fixed front face'),
        'rear': dict(use=True, thread='M3', bc=47.0, z=-54.5, at=(45, 135, 225, 315), clear=(3.3, 4.0), thread_to=9.0, bolt=8.5, note='through 4 mm of cover, then 5 mm of thread'),
        'front factory': dict(use=False, thread='cross recess', bc=48.0, z=-1.0, at=(0, 60, 120, 180, 240, 300), note='leave it in'),
        'rear factory': dict(use=False, thread='countersunk', xy=((13.0, 20.5), (-13.0, 20.5), (20.0, -13.5), (-20.0, -13.5)), z=-54.5, note='holds the rear cover, leave it in'),
        'side factory': dict(use=False, thread='cross recess', r=27.5, z=-38.0, at=(0, 60, 120, 180, 240, 300), note='leave it in')}}

SOCKET_FACE = 23.97                                                       # mouth of the power socket, from the actuator axis
PLUG_FRAME = {k: ((0.0, -SOCKET_FACE, z), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, -1.0, 0.0)) for k, z in (('ak45_10', -36.05), ('ak45_36', -45.5))}
PIN_X = (-4.24, 0.76, 4.61)                                               # power pins 5.00 apart, CAN pins 3.85 further (Amass drawing)


def _flat_screw(r, hole, l, af):
    """factory screw: origin on the head face, shank toward -Z, hex recess of width af or a cross recess (af None)"""
    h = r - hole
    s = cone(hole, -h, r, 0) + cyl(hole, -l, -h)
    if af:
        return one(s - Pos(0, 0, -1.5) * extrude(RegularPolygon(af / math.sqrt(3), 6), 2))
    return one(s - Pos(0, 0, 0.02) * (box(-1.25, -.3, -.8, 1.25, .3, 1) + box(-.3, -1.25, -.8, .3, 1.25, 1)))


def _tapped(x, y, z, sign, tap, major, to, clear=None):
    """cutter for a threaded hole that goes from face z in direction sign (-1: down)"""
    f = lambda d: z + sign * d
    q = cyl(tap / 2, f(-1), f(to), x, y)
    if clear:
        q += cyl(clear[0] / 2, f(-1), f(clear[1]), x, y)
    else:                                                                 # 45 degree lead-in to the major diameter
        c = (major - tap) / 2
        q += cone(tap / 2, f(c), major / 2, z, x, y) if sign < 0 else cone(major / 2, z, tap / 2, f(c), x, y)
    return q


def _power_socket():
    """Amass XT30PW(2+2)-M in the plug frame: mouth at z = 0, body toward -Z. Outline from the Amass drawing"""
    b = box(-6.95, -2.6, -8.8, 6.95, 2.6, 0)
    b += box(-7.75, -.45, -3.6, 7.75, .45, -1.0)                          # ears, 15.50 over all
    x0, x1 = PIN_X[0] - 1.97, PIN_X[1] + 1.95
    b -= Pos(0, 0, -6.0) * extrude(make_face(Polyline((x0, -1.95), (x1 - 1.0, -1.95), (x1, -.95), (x1, .95), (x1 - 1.0, 1.95), (x0, 1.95), close=True)), 7)
    b -= box(2.95, -2.2, -5.9, 6.4, 2.2, 1)
    b += box(-2.15, -2.0, -6.0, -1.35, -1.15, -.4)                        # coding rib between the power pins
    pins = []
    for x in PIN_X[:2]:
        p = cyl(1.15, -8.0, -2.15, x) + Pos(x, 0, -2.15) * (Sphere(1.15) & cyl(2, 0, 2))
        pins.append(one(p - box(x - 1.3, -.15, -5.0, x + 1.3, .15, 0) - box(x - .15, -1.3, -5.0, x + .15, 1.3, 0)))
        b -= cyl(1.15, -8.0, -5.5, x)
    for y in (-1, 1):
        pins.append(one(box(PIN_X[2] - .25, y - .25, -8.0, PIN_X[2] + .25, y + .25, -1.6)))
        b -= box(PIN_X[2] - .25, y - .25, -8.0, PIN_X[2] + .25, y + .25, -5)
    return one(b), pins


def _serial_socket():
    """CJT A1257WR-S-3P, 3 pins at 1.25: mouth at z = 0, body toward -Z, +Y toward the output side"""
    b = box(-3.5, -2.125, -4.05, 3.5, 2.125, 0)
    b -= box(-2.5, -1.625, -3.4, 2.5, .42, 1) + box(-1.5, -.3, -3.4, 1.5, 1.6, 1)
    b -= [box(s * 2.5 - .5, 1.0, -.8, s * 2.5 + .5, 1.6, 1) for s in (-1, 1)]
    b -= [box(s * 3.35 - .3, -2.5, -3.5, s * 3.35 + .3, -.1, -.6) for s in (-1, 1)]
    pins = []
    for k in (-1, 0, 1):
        q = box(1.25 * k - .125, -.85, -3.8, 1.25 * k + .125, -.35, -.7)
        b -= q
        pins.append(one(q))
    return one(b), pins


def _actuator(name, R, ring_in, ring, z_cover, z_rear, recess, shaft, power_win, serial_win, z_serial, seats, joints):
    """R body radius, ring_in radius of the front opening, z_cover joint of the rear cover, z_rear rear face, recess (radius, depth, chamfer) in the disc,
    windows (half width, z from, z to), seats {hole group: (head radius, hole radius, sunk depth, screw length, hex or None)}"""
    H = HOLES[name]
    body = cyl(R, z_cover, ring - .5) + cone(R, ring - .5, R - .5, ring)
    body -= cyl(ring_in, -2.05, 1) + cyl(17.8, -7.2, 0)
    cover = cyl(R, z_rear + .5, z_cover) + cone(R - .5, z_rear, R, z_rear + .5)
    w, z0, z1 = power_win
    body -= box(-w, -R - 1, z0, w, -14.9, z1)
    w, z0, z1 = serial_win
    body -= Rot(0, 0, 25) * box(19.5, -w, z0, R + 1, w, z1)
    for z in joints:                                                      # hairline where two housing parts meet
        body -= cyl(R + 1, z - .1, z + .1) - cyl(R - .2, z - 1, z + 1)
    rr, rd, rc = recess
    disc = cyl(18.5, -2.0, -.5) + cone(18.5, -.5, 18.0, 0) + cyl(17.6, -7.0, -2.0)
    disc -= cyl(rr, -rd, 1) + cone(rr, -rc, rr + rc, 0) + cyl(4.0, -8, 1)
    extra = []
    for k, h in H.items():
        z = h['z']
        for i, (x, y) in enumerate(h.get('xy') or [polar(h.get('r', h.get('bc', 0) / 2), a) for a in h['at']]):
            if k in ('disc', 'front', 'rear'):
                tap, major = {'M2.5': (2.05, 2.5), 'M3': (2.5, 3.0)}[h['thread']]
                t = _tapped(x, y, z, 1 if k == 'rear' else -1, tap, major, h['thread_to'], h['clear'])
                if k == 'disc':
                    disc -= t
                else:
                    body -= t
                    cover -= t
            elif k == 'disc small':
                disc -= cyl(1.0, -h['depth'], 1, x, y)
            elif k == 'pins':
                disc -= cyl(2.0, -5.0, 1, x, y)
                extra.append(tag(one(cyl(2.0, -5.0, 1.8, x, y) + cone(2.0, 1.8, 1.8, 2.0, x, y)), 'Torque pin 4 mm', STEEL))
            else:                                                         # factory screws in their seats
                r, hole, sunk, l, af = seats[k]
                if 'r' in h:
                    n = Vector(*polar(1, h['at'][i]), 0)
                    at = Plane(origin=(x, y, z), x_dir=Vector(0, 0, 1).cross(n), z_dir=n).location
                else:
                    at = Pos(x, y, z) * (Rot(180, 0, 0) if k == 'rear factory' else Rot(0, 0, 0))
                at = at * Pos(0, 0, -sunk)
                cut = at * (cyl(hole, -l, -(r - hole)) + cone(hole, -(r - hole), r, 0) + cyl(r, 0, 3))
                body -= cut
                if k == 'rear factory':
                    cover -= cut
                extra.append(tag(at * _flat_screw(r, hole, l, af), 'Factory screw, leave it in', DARK))
    bearing = cyl(4.0, -7.0, -3.0) - cyl(shaft, -8, 1)
    end = cyl(shaft, -7.0, -3.2) + cone(shaft, -3.2, shaft - .2, -3.0)
    sock, pins = _power_socket()
    ser, spins = _serial_socket()
    n = Vector(*polar(1, 25), 0)
    ps = Plane(origin=(n.X * 24.0, n.Y * 24.0, z_serial), x_dir=Vector(0, 0, 1).cross(n), z_dir=n).location * Pos(-.18, 0, 0)
    o, x, y, z = PLUG_FRAME[name]
    pp = Plane(origin=o, x_dir=x, z_dir=z).location
    label = {'ak45_10': 'AK45-10', 'ak45_36': 'AK45-36'}[name]
    return ([tag(one(body), label + ' body, fixed', DARK), tag(one(cover), label + ' rear cover, fixed', DARK), tag(one(disc), label + ' output disc, turns', ALU),
             tag(one(bearing), 'Shaft bearing', STEEL), tag(one(end), 'Rotor shaft end', GREY), tag(pp * sock, 'Power and CAN socket', BLACK), tag(ps * ser, 'Serial socket', WHITE)]
            + [tag(pp * q, 'Socket pin', BRASS) for q in pins] + [tag(ps * q, 'Serial pin', BRASS) for q in spins] + extra)


def ak45_10():
    return _actuator('ak45_10', 26.5, 18.7, -1.0, -39.7, -45.2, (7.5, 2.0, .5), 2.0, (9.25, -39.7, -32.0), (5.0, -39.7, -33.2), -36.575,
                     {'front factory': (2.3, 1.3, .55, 5.0, 1.5), 'rear factory': (2.0, 1.1, .5, 4.0, 1.25), 'side factory': (2.2, 1.3, 0, 5.0, 1.5)}, (-4.0,))


def ak45_36():
    return _actuator('ak45_36', 27.5, 20.5, -1.0, -49.0, -54.5, (9.0, 1.5, .3), 2.5, (9.25, -49.0, -41.5), (5.0, -49.0, -43.0), -46.025,
                     {'front factory': (2.0, 1.25, 0, 5.0, None), 'rear factory': (2.25, 1.2, .5, 4.0, 1.5), 'side factory': (2.2, 1.25, 0, 5.0, None)}, (-40.5,))


# ------------------------------------------------------------------ plug with wires
PLUG = dict(depth=5.9, collar=.8, back=3.8, cup=5.9, sleeve=12.0, wire_d=3.0, can_d=1.2, bend_r=12.0)      # z values in the plug frame; bend_r at the wire axis


def plug_reach(sleeve=None, bend_r=None):
    """distance from the actuator axis to the outside of the bent power wires"""
    return SOCKET_FACE + PLUG['back'] + (PLUG['sleeve'] if sleeve is None else sleeve) + (PLUG['bend_r'] if bend_r is None else bend_r) + PLUG['wire_d'] / 2


def _wire(x, y, r, z0, z1, bend, bend_r, tail, inner):
    """round wire from z0 up to z1, then a quarter bend toward the unit direction bend, then a straight tail"""
    if bend is None:
        return cyl(r, z0, z1 + tail, x, y)
    dx, dy = bend
    c = inner + bend_r                                                    # one bend centre for all wires, so they stay parallel
    rr = c - (x * dx + y * dy)
    piv = Vector(x + dx * rr, y + dy * rr, z1)
    f = Pos(x, y, z1) * Circle(r)
    s = cyl(r, z0, z1, x, y) + revolve(f, Axis(piv, Vector(-dy, dx, 0)), 90)
    end = piv + Vector(0, 0, rr)
    return s + Plane(origin=end, z_dir=(dx, dy, 0)).location * Cylinder(r, tail, align=CC)


def ak45_plug(bend=None, sleeve=None, bend_r=None, tail=10.0):
    """Amass XT30(2+2)-F with four wires, drawn plugged in. bend: None (straight) or a direction in the plug frame, for example (0, -1) toward the actuator rear"""
    P = PLUG
    sleeve = P['sleeve'] if sleeve is None else sleeve
    bend_r = P['bend_r'] if bend_r is None else bend_r
    a, b, c = PIN_X
    z0, zc, zb = -P['depth'], P['collar'], P['back']
    x0, x1 = a - 1.85, b + 1.80
    h = Pos(0, 0, z0) * extrude(make_face(Polyline((x0, -1.85), (x1 - 1.0, -1.85), (x1, -.85), (x1, .85), (x1 - 1.0, 1.85), (x0, 1.85), close=True)), zc - z0 + .1)
    h -= box(b - 3.04, -3, z0 - 1, b - 1.86, -.98, .3)                    # slot for the coding rib
    h += box(b + 2.66, -2.0, z0, b + 4.96, 2.0, zc + .1) + box(b + 2.66, -2.0, -1.2, b + 5.46, 2.0, zc + .1)
    h += Pos((b - 7.02 + b + 5.61) / 2, 0, zc) * extrude(RectangleRounded(12.63, 4.14, .6), zb - zc) + box(b + 2.7, -2.22, zc, b + 5.61, 2.22, zb)
    h += box(b - 7.43, -1.0, zb - 2.0, b + 6.03, 1.0, zb) + box(b - 2.6, 1.5, zb - 1.5, b - .6, 2.43, zb)
    h -= box(b + 4.69, -3, -3.04, b + 6, 3, -1.2)                         # latch notch on the CAN side
    out = []
    zs = zb + sleeve
    inner = max(x * bend[0] for x in PIN_X[:1] + PIN_X[2:]) if bend and bend[0] else (0 if bend else 0)
    if bend and bend[1]:
        inner = 0
    for x, col, n in ((a, RED, 'Power wire'), (b, BLACK, 'Power wire')):          # red far from the CAN pins, as in the photo of the maker cable
        h -= cyl(1.35, z0 - 1, zb + 1, x)
        t = cyl(1.35, z0 + .1, P['cup'], x) - cyl(1.17, z0 - 1, 1.0, x) - cyl(1.0, 4.0, 9, x) - box(x - .75, -3, 4.6, x + .75, 3, 9)      # solder end: a fork, slot 1.5 wide and 1.3 deep
        out.append(tag(one(t), 'Power contact', BRASS))
        w = _wire(x, 0, 1.5, P['cup'], zs, bend, bend_r, tail, inner) + cyl(.98, 4.0, P['cup'], x)
        s = cyl(1.8, zb + .05, zs, x) - cyl(1.35, zb - 1, P['cup'], x) - cyl(1.5, P['cup'], zs + 1, x)
        out += [tag(one(w), n, col), tag(one(s), 'Shrink sleeve', col)]
    for y, col in ((1, WHITE), (-1, BLUE)):
        h -= box(c - .31, y - .31, z0 - 1, c + .31, y + .31, 1.0) + cyl(P['can_d'] / 2, .9, zb + 1, c, y)
        out.append(tag(one(_wire(c, y, P['can_d'] / 2, 1.0, zs, bend, bend_r, tail, inner)), 'CAN wire', col))
    return [tag(one(h), 'XT30(2+2)-F housing', BLACK)] + out


# ------------------------------------------------------------------ springs
G_STEEL, E_STEEL = 79300.0, 206000.0                                      # N/mm2, cold drawn spring wire
LBF, INCH = 4.44822, 25.4


def spring_rate(od, wire, active, G=G_STEEL):
    """N/mm of a round wire coil spring, k = G d^4 / (8 D^3 n)"""
    return G * wire ** 4 / (8 * (od - wire) ** 3 * active)


def active_coils(od, wire, rate, G=G_STEEL):
    return G * wire ** 4 / (8 * (od - wire) ** 3 * rate)


def stress(force, od, wire, wahl=True):
    """shear stress in N/mm2, tau = K 8 F D / (pi d^3), Wahl factor K = (4C - 1)/(4C - 4) + 0.615/C, C = D/d"""
    D = od - wire
    C = D / wire
    return ((4 * C - 1) / (4 * C - 4) + .615 / C if wahl else 1.0) * 8 * force * D / (math.pi * wire ** 3)


def torsion_rate(od, wire, active, E=E_STEEL):
    """N mm per degree of a torsion spring, k = E d^4 / (10.8 D n) per turn (10.8 instead of 10.2: friction between the coils)"""
    return E * wire ** 4 / (10.8 * (od - wire) * active) / 360


def torsion_stress(moment, od, wire):
    """bending stress in N/mm2, inner fibre factor K = (4C^2 - C - 1)/(4C(C - 1))"""
    C = (od - wire) / wire
    return (4 * C * C - C - 1) / (4 * C * (C - 1)) * 32 * moment / (math.pi * wire ** 3)


def wire_mass(od, wire, turns, extra=0.0, rho=7.85e-3):
    return math.pi / 4 * wire ** 2 * (math.pi * (od - wire) * turns + extra) * rho


def _on_cylinder(R, pieces):
    """curve on a cylinder of radius R as a list of edges; pieces: ((turn, height, slope), (turn, height, slope)), slope in mm per turn. Equal slopes give a true helix"""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge
    from OCP.BRepLib import BRepLib
    from OCP.Geom import Geom_CylindricalSurface
    from OCP.Geom2d import Geom2d_BezierCurve
    from OCP.gp import gp_Ax3, gp_Pnt2d
    from OCP.collections import Array1_gp_Pnt2d
    srf, out = Geom_CylindricalSurface(gp_Ax3(), R), []
    for (t0, h0, s0), (t1, h1, s1) in pieces:
        w = (t1 - t0) / 3
        q = [(t0, h0), (t0 + w, h0 + w * s0), (t1 - w, h1 - w * s1), (t1, h1)] if abs(s0 - s1) > 1e-9 else [(t0, h0), (t1, h1)]
        a = Array1_gp_Pnt2d(1, len(q))
        for k, (t, h) in enumerate(q):
            a.SetValue(k + 1, gp_Pnt2d(2 * math.pi * t, h))
        e = BRepBuilderAPI_MakeEdge(Geom2d_BezierCurve(a), srf).Edge()
        BRepLib.BuildCurves3d_s(e, 1e-5, MaxSegment=2000)
        out.append(Edge(e))
    return out


def _spline(points):
    return [Edge.make_spline([Vector(*p) for p in points])]


def _sweep(edges, wire):
    """round wire along edges that join smoothly, one face per edge"""
    from OCP.BRepOffsetAPI import BRepOffsetAPI_MakePipeShell
    from OCP.gp import gp_Dir
    e, path = edges[0], Wire(edges)
    prof = (Plane(origin=e @ 0, z_dir=e % 0).location * Circle(wire / 2)).face().outer_wire()
    want = math.pi / 4 * wire ** 2 * sum(q.length for q in edges)
    for mode in (True, gp_Dir(0, 0, 1), False):                           # Frenet frame gives the smallest file, fixed Z direction for straight legs, corrected Frenet for hooks
        b = BRepOffsetAPI_MakePipeShell(path.wrapped)
        b.SetMode(mode)
        b.SetMaxSegments(600)
        b.SetTolerance(.005, .005, .02)
        b.Add(prof.wrapped)
        b.Build()
        if b.IsDone() and b.MakeSolid():
            s = one(Shape.cast(b.Shape()))
            if s.is_valid and abs(s.volume / want - 1) < .02:
                return s
    raise RuntimeError('spring sweep failed')


def _helix(R, t0, h0, t1, h1, turns=8):
    """true helix from turn t0 to t1 in pieces of about 8 turns (longer pieces mesh badly, up to 0.2 mm off the wire)"""
    n, p = max(1, round((t1 - t0) / turns)), (h1 - h0) / (t1 - t0)
    q = [(t0 + (t1 - t0) * i / n, h0 + (h1 - h0) * i / n, p) for i in range(n + 1)]
    return list(zip(q, q[1:]))


PPT = 12                                                                  # curve points per turn


def _coil(R, f, turns, start=0.0, n=PPT):
    """points on a coil of radius R; f(turn) gives the height"""
    m = max(4, round(turns * n))
    return [(R * math.cos(2 * math.pi * (start + t)), R * math.sin(2 * math.pi * (start + t)), f(t)) for t in (turns * i / m for i in range(m + 1))]


def compression_spring(name, od, wire, active, length, closed=True, ground=True):
    """any drawn length between the solid length and the free length; closed: one dead coil per end; ground: flat ends"""
    d, R = wire, (od - wire) / 2
    end = .02 * d if ground else d / 2                                    # height of the wire centre at the tip
    if not closed:
        q = _helix(R, 0, end, active, length - end)
        if q[0][0][2] < d:
            raise ValueError(f'{name}: {length} mm is shorter than the solid length')
    else:
        pd, soft, n = 1.012 * d, .3, active + 2                           # dead coils lie against each other with a hair of air; pitch changes over 0.3 turn
        a0, a1 = 1 + soft, n - 1 - soft
        p = (length - 2 * end - 2 * pd - soft * pd) / (active - soft)     # pitch of the active coils
        if p < d:
            raise ValueError(f'{name}: {length} mm is shorter than the solid length, about {(active + 2) * d:.1f} mm')
        h0, h1 = end + pd, end + pd + soft * (pd + p) / 2
        top = length
        q = [((0, end, pd), (1, h0, pd)), ((1, h0, pd), (a0, h1, p))] + _helix(R, a0, h1, a1, top - h1)
        q += [((a1, top - h1, p), (n - 1, top - h0, pd)), ((n - 1, top - h0, pd), (n, top - end, pd))]
    s = _sweep(_on_cylinder(R, q), d)
    if ground:
        s = one(s - Pos(0, 0, -5) * Box(2 * od, 2 * od, 10) - Pos(0, 0, length + 5) * Box(2 * od, 2 * od, 10))
    return [tag(s, name, STEEL)]


def extension_spring(name, od, wire, active, length, ends='cut'):
    """length over the coil body (outside of the first wire to outside of the last); ends 'cut' or 'hook' (open loops on the axis, added outside the length).
    With hooks the origin stays at the end of the coil body, so the lower hook reaches below z = 0"""
    d, R = wire, (od - wire) / 2
    pitch = (length - d) / active
    if pitch < .999 * d:
        raise ValueError(f'{name}: shorter than close wound, {(active + 1) * d:.1f} mm')
    if ends == 'cut':
        return [tag(_sweep(_on_cylinder(R, _helix(R, 0, d / 2, active, length - d / 2)), d), name, STEEL)]
    if ends != 'hook':
        raise ValueError("ends: 'cut' or 'hook'")
    dl, s = math.radians(37), pitch / (2 * math.pi * R)
    rise = R * math.sin(dl)                                               # height of the bend from the coil into the loop
    a = .55 * rise

    def hook(z, turn, sg):
        """bend and open loop of the coil radius, middle of the loop on the spring axis; sg 1 at the top, -1 at the bottom. Edges run away from the coil"""
        w = 2 * math.pi * turn + sg * dl                                  # direction of the loop plane
        q = lambda x, y, h: Vector(x * math.cos(w) - sg * y * math.sin(w), x * math.sin(w) + sg * y * math.cos(w), z + sg * h)
        p0 = (R * math.cos(dl), -R * math.sin(dl), 0)
        p1 = (p0[0] + a * math.sin(dl), p0[1] + a * math.cos(dl), a * s)
        lp = lambda v: q(R * math.cos(math.radians(v)), 0, rise + R * math.sin(math.radians(v)))
        return [q(*p0), q(*p1), q(R, 0, rise - a), q(R, 0, rise)], [lp(0), lp(95), lp(190)]
    (b0, l0), (b1, l1) = hook(d / 2, 0, -1), hook(length - d / 2, active, 1)
    e = [Edge.make_three_point_arc(*l0[::-1]), Edge.make_bezier(*b0[::-1])] + _on_cylinder(R, _helix(R, 0, d / 2, active, length - d / 2))
    return [tag(_sweep(e + [Edge.make_bezier(*b1), Edge.make_three_point_arc(*l1)], d), name, STEEL)]


def torsion_spring(name, od, wire, active, leg, angle=0.0, gap=.05):
    """close wound body with two straight tangent legs of length leg; active: turns of the body. The first leg points to -Y at x = +R;
    angle turns the second end further, in degrees, for example to show the loaded spring"""
    d, R = wire, (od - wire) / 2
    n, p = active + angle / 360, d + gap
    pts = _coil(R, lambda t: d / 2 + p * t, n, n=16)
    a = 2 * math.pi * n
    m = 6
    lo = [(R, -leg * i / m, d / 2) for i in range(m, 0, -1)]
    x, y, z = pts[-1]
    hi = [(x - math.sin(a) * leg * i / m, y + math.cos(a) * leg * i / m, z) for i in range(1, m + 1)]
    return [tag(_sweep(_spline(lo + pts + hi), d), name, STEEL)]


S9664 = dict(od=.625 * INCH, wire=.063 * INCH, rate_full=.22 * LBF / INCH, preload=2.32 * LBF, full=36 * INCH)
S9657 = dict(od=.975 * INCH, wire=.096 * INCH, rate=16 * LBF / INCH, free=4 * INCH, max_load=41 * LBF, max_len=1.383 * INCH)
S9664['cut'] = 62.8
S9664['active'] = S9664['cut'] / S9664['wire'] - 1                        # turns of a close wound piece 62.8 mm long
S9657['active'] = active_coils(S9657['od'], S9657['wire'], S9657['rate'])


def spring_9664k27(length=85.0):
    return extension_spring('Extension spring, 9664K27 cut to 62.8', S9664['od'], S9664['wire'], S9664['active'], length)


def spring_9657k517(length=70.2):
    return compression_spring('Compression spring 9657K517', S9657['od'], S9657['wire'], S9657['active'], length)


def calc():
    s = S9664
    n = s['full'] / s['wire'] - 1
    k = spring_rate(s['od'], s['wire'], n)
    kc = spring_rate(s['od'], s['wire'], s['active'])
    f = s['preload'] + kc * (85.0 - s['cut'])
    print('9664K27, full 36 in, close wound: %.1f turns, k = %.4f N/mm calculated, %.4f catalogue (%+.1f %%)' % (n, k, s['rate_full'], 100 * (k / s['rate_full'] - 1)))
    print('   cut to %.1f: %.2f turns, k = %.3f N/mm, force at 85.0 mm = %.1f + %.1f = %.1f N, stress %.0f N/mm2' % (s['cut'], s['active'], kc, s['preload'], f - s['preload'], f, stress(f, s['od'], s['wire'])))
    s = S9657
    k = s['rate']
    k2 = s['max_load'] / (s['free'] - s['max_len'])
    solid = (s['active'] + 2) * s['wire']
    print('9657K517: catalogue k = %.3f N/mm, from load and length %.3f (%+.1f %%). This rate needs %.2f active coils, solid length then %.1f mm, catalogue length at the load limit %.1f mm' % (k, k2, 100 * (k2 / k - 1), s['active'], solid, s['max_len']))
    f = k * (s['free'] - 70.2)
    print('   at 70.2 mm: %.1f N, %.0f %% of the load limit, stress %.0f N/mm2; at the load limit %.0f N: %.0f N/mm2' % (f, 100 * f / s['max_load'], stress(f, s['od'], s['wire']), s['max_load'], stress(s['max_load'], s['od'], s['wire'])))


PARTS = {'ak45_10': ak45_10, 'ak45_36': ak45_36, 'ak45_plug': ak45_plug, 'ak45_plug_bent': lambda: ak45_plug(bend=(0, -1)),
         'spring_9664k27': spring_9664k27, 'spring_9657k517': spring_9657k517}
CATALOG = {
    'ak45_10': dict(
        what='CubeMars AK45-10 V3.0 KV75 actuator, 10:1, 24 V, CAN',
        dims='53 dia (+/-0.15) x 45.2 long (+/-0.3) with the 1 mm boss, disc 37 dia. Plug at -90 deg, serial socket at +25 deg. '
             'Disc: 3 x M2.5, 6 deep, on 27 at 75, 195, 315 deg (it turns; angle as drawn by the maker). Front ring: 3 x M2.5, 5 deep, on 47.5 at 15, 135, 255 deg. '
             'Rear: 4 x M2.5, 5 deep, on 47 at 45, 135, 225, 315 deg. Not ours: three plain 2.0 holes on 24.4 in the disc, countersunk screws front (75, 195, 315 deg), '
             'rear (57.3, 122.7, 212.7, 327.3 deg) and side (105, 225, 345 deg). Centre recess 15 dia x 2.0 deep with 0.5 chamfer, then 8 dia to 3.0. '
             'Screw reach below the face: disc 5.5, front and rear 4.5, see the warning at HOLES. No fit is given for the boss or the recess',
        g=262.0, g_from='maker page', mat='6061', mat_note='housing metal is not named by the maker, 6061 is only the colour and density class here',
        source='https://www.cubemars.com/data/cms/202612/ak45-10-v3-0-kv75-2d-drawing.pdf (opened), maker STEP file measured (private copy)',
        buy=[dict(supplier='CubeMars', pn='AK45-10 V3.0 KV75', link='https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html', price='US$155.90', pack=1,
                  stock='not shown on the page', date='2026-12-25')]),
    'ak45_36': dict(
        what='CubeMars AK45-36 V3.0 KV80 actuator, 36:1, 24 V, CAN',
        dims='55 dia (+/-0.15) x 56.5 long (+/-0.3) with the 1 mm boss and the 2 mm pins, disc 37 dia. Plug at -90 deg, serial socket at +25 deg. '
             'Disc: 6 x M3, 4.5 deep, on 27 at 30 + 60k deg, 3 pins 4 (0/-0.01) on 24 at 0, 120, 240 deg, recess 18 (+0.02/0) x 1.5. Front: 6 x M3, 4 deep, on 48 at 30 + 60k deg. '
             'Rear: 4 x 3.3, 4 deep, then M3, 5 deep, on 47 at 45 + 90k deg. Not ours: 6 cross screws in front at 60k deg, 4 countersunk at the rear, 6 on the side. '
             'Screw reach below the face: disc 4.0, front 3.5, rear 8.5',
        g=349.0, g_from='maker page', mat='6061', mat_note='housing metal is not named by the maker',
        source='https://www.cubemars.com/data/cms/202612/ak45-36-v3-0-kv80-2d-drawing.pdf (opened), maker STEP file measured (private copy)',
        buy=[dict(supplier='CubeMars', pn='AK45-36 V3.0 KV80', link='https://www.cubemars.com/product/ak45-36-v3-0-kv80-robotic-actuator.html', price='US$185.90', pack=1,
                  stock='not shown on the page', date='2026-12-25')]),
    'ak45_plug': dict(
        what='Amass XT30(2+2)-F, power and CAN plug for both actuators, with four straight wire stubs',
        dims='Goes 5.9 into the socket, housing stands 3.8 out of it, 13.5 x 4.65 over all; power contacts 5.00 apart, CAN contacts 2.00 apart, 3.85 further. '
             'Maker cable: bare plug without a cover, shrink sleeves on the two power wires. Not from a datasheet: wires 3.0 and 1.2 dia and the 12 long sleeve are scaled from the '
             'photo of the maker cable, 12 bend radius is our rule (4 x wire). The power pins are drawn 2.3 dia, that is squeezed; free they are about 2.5. '
             'Wire colours follow the photo of the maker cable, check plus and minus on the real cable',
        g=1.9, g_from='calculated from volume and density', mat='pom', mat_note='real housing is PA66, contacts gold plated brass H59-1',
        source='https://datasheet.lcsc.com/datasheet/pdf/8a36c80ffc29e926cf78cd59e3e4c412.pdf (plug, opened), '
               'https://atta.szlcsc.com/upload/public/pdf/source/20240112/A815AE62CB016131F8636555ECBDABF7.pdf (socket XT30PW(2+2)-M, opened)',
        buy=[dict(supplier='CubeMars', pn='one Power CAN cable comes with the actuator', link='https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html', price='included', pack=1,
                  stock='packing list on the page', date='2026-12-25'),
             dict(supplier='DigiKey', pn='XT30(2+2)-F', link='https://www.digikey.ca/en/products/result?keywords=XT30%282%2B2%29-F', price='none', pack=0,
                  stock='search gave 0 results. The search "XT30 2+2" leads only to a Seeed splitter board, 1597-100045091-ND, not to a plug', date='2026-12-25'),
             dict(supplier='AliExpress', pn='XT30 (2+2) Female', link='https://www.aliexpress.com/item/1005008255764206.html', price='C$2.89 (C$2.09 each from 10)', pack=1,
                  stock='on sale, number not shown', date='2026-12-25'),
             dict(supplier='AliExpress', pn='XT30 (2+2) Female 50 cm, moulded cable, 18 AWG and 28 AWG', link='https://www.aliexpress.com/item/1005008255764206.html',
                  price='C$9.89 (C$8.39 each from 5)', pack=1, stock='on sale, number not shown. The moulded head is bigger than this model, size not given', date='2026-12-25'),
             dict(supplier='CubeMars', pn='AK V3.0 Cables, 300 mm power and CAN + 300 mm serial', link='https://www.cubemars.com/product/cables.html', price='US$5.00', pack=1,
                  stock='not shown. The AK45 V3.0 is missing in the list of matching motors, the connector is the same', date='2026-12-25'),
             dict(supplier='LCSC', pn='C19268028, XT30(2+2)-F.G.B', link='https://www.lcsc.com/product-detail/C19268028.html', price='US$0.3843', pack=1,
                  stock='6,494 in stock', date='2026-12-25')]),
    'ak45_plug_bent': dict(
        what='The same plug, wires bent toward the rear of the actuator after the sleeve',
        dims='Outside of the bent wires is 53.3 from the actuator axis with the 12 sleeve and 12 bend radius, 26.8 outside the 53 dia body. plug_reach() gives other cases',
        g=2.7, g_from='calculated from volume and density', mat='pom', mat_note='real housing is PA66', source='same as ak45_plug', buy=[]),
    'spring_9664k27': dict(
        what='Extension spring stock McMaster 9664K27, cut to 62.8 of coil, drawn at 85.0 (gripper closed)',
        dims='OD 15.875 (0.625 in), wire 1.600 (0.063 in), 38.25 turns, plain cut ends. Catalogue: 2.32 lb preload, 0.22 lbf/in for the full 36 in. '
             'Calculated for the cut piece: 0.584 N/mm, 23.3 N at 85.0. All turns count as active, so 62.8 is the free coil between the plugs; turns that sit on a plug come on top',
        g=27.1, g_from='calculated from volume and density', mat='steel', source='https://www.mcmaster.com/9664K27/ (opened)',
        buy=[dict(supplier='McMaster-Carr', pn='9664K27', link='https://www.mcmaster.com/9664K27/', price='US$8.74', pack='1 piece, 36 in long', stock='In stock', date='2026-12-25')]),
    'spring_9657k517': dict(
        what='Compression spring McMaster 9657K517, drawn at 70.2 (gripper closed)',
        dims='OD 24.765 (0.975 in), ID 19.89 (0.783 in), wire 2.438 (0.096 in), free length 101.6 (4 in), closed and ground. Catalogue: 16 lbf/in, 41 lb at 1.383 in (35.1). '
             '11.24 active coils, worked back from the rate, the page gives no number. Calculated: 88 N at 70.2',
        g=33.7, g_from='calculated from volume and density', mat='steel', source='https://www.mcmaster.com/9657K517/ (opened)',
        buy=[dict(supplier='McMaster-Carr', pn='9657K517', link='https://www.mcmaster.com/9657K517/', price='US$12.31', pack=6, stock='In stock', date='2026-12-25')])}


def write(name, parts=None):
    c = Compound(label=name, children=parts or PARTS[name]())
    os.makedirs(os.path.join(HERE, 'step'), exist_ok=True)
    f = os.path.join(HERE, 'step', name + '.step')
    export_step(c, f)
    b = c.bounding_box()
    print(f'{name:16s} solids {len(c.solids()):2d}  valid {all(s.is_valid for s in c.solids())}  vol {c.volume:8.1f} mm3  box', [round(v, 2) for v in (*b.min, *b.max)],
          f' faces {len(c.faces())}  {os.path.getsize(f) / 1024:.0f} kB', flush=True)
    return c


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a == ['list']:
        for k, v in CATALOG.items():
            print(f"{k:16s} {v['g']:6.1f} g  {v['what']}")
    elif a == ['calc']:
        calc()
    else:
        for n in (PARTS if a == ['all'] else a):
            write(n)
