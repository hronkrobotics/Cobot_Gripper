"""Machined parts of the drive of OLGA Link, owner DRIVE. Designed, not built. Cam Disc and Motor Plate: world frame, closed hand. Lever Plate: frame of the right inner arm.

    Cam Disc       7075-T6, milled from both sides, hard anodised black 0.05. The printed trial cam is in tools.py: groove 13.3, without springs, at most 0.3 N m
    Motor Plate    6061 sheet 3, laser cut, countersunk and one thread by hand
    Lever Plate    7075-T6 sheet 4, milled. One part, ordered twice. The builder cuts the countersinks by hand, one plate from each side: so one becomes the right plate, the other the left
    Stop Strip     rubber 1.6, cut with a knife, glued into the round ends of the grooves
Tight: groove 13.10 +0.05/0 before anodising (it must never jam a 13.00 bearing), holes of the two pins 8 and 5: +0.01 to +0.03 after anodising (masked or reamed by hand), pins g6, they slide in and are bonded with Loctite 638: it opens only with heat."""
from fx import *
import params as P
from helpers import *

WAY = [(-31.0, 18.0, 6.0), (-22.6, 29.4, 4.5), (-12.7, 35.9, 4.5), (-0.8, 39.0, 3.0), (8.2, 38.8, 3.0), (15.2, 37.2, 2.4),
       (29.9, -22.1, 4.5), (22.3, -30.9, 4.5), (13.6, -36.5, 3.0), (5.0, -39.2, 3.0), (-2.3, -40.0, 2.4)]              # light holes in the land between the grooves, only four drills: 12, 9, 6, 4.8. Walls 2.0 or more


DOT = (-5.8, 41.6)                                                       # mark on the front, from the motor axis: at the top = hand closed


def cam_disc(name='Cam Disc', width=None):
    """Two spiral grooves, 4.6 deep: each is calculated for its own arm, so they are not the same curve. The dot on the front stands at the top when the hand is closed. width = another groove, for the trial cam"""
    p = Part(name)
    y0, y1 = P.CAM_Y
    w = lambda q: [(x, z + P.MZ) for x, z in q]
    p.ext('xz', circle(0, P.MZ, P.CAM_R), y0, y1, NEW, name='Disc')
    p.chamfer(p.rim('y', y1), 0.6, 'Front edge')
    p.chamfer(p.rim('y', y0), 0.6, 'Rear edge')
    p.ext('xz', circle(0, P.MZ, 17.4), P.YM, y0 + 0.5, JOIN, name='Boss on the turning disc of the motor')
    p.ext('xz', circle(0, P.MZ, 7.45), P.YM - 1.4, P.YM + 0.5, JOIN, name='Centring in the 15 mm recess of the motor')
    for s in (1, -1):
        p.cut('xz', band(s, width), P.GROOVE_Y, y1 + 1, name='Groove, ' + ('right' if s > 0 else 'left') + ' arm')
    hub = P.round3(13.5, P.HUB_A)
    p.cut('xz', [circle(x, z, 2.7) for x, z in hub], 17.0, y1 + 1, name='Heads of the M2.5 screws')
    p.hole([(x, 17.0, z) for x, z in hub], '-y', 2.8, 9, head=5.7, name='M2.5 countersunk, motor disc')
    a = math.radians(P.RING_A)
    p.cut('xz', circle(23.75 * math.cos(a), P.MZ + 23.75 * math.sin(a), 2.7), y0 - 1, y1 + 1, name='Way to the three motor screws')
    p.cut('xz', [circle(x, z + P.MZ, r) for x, z, r in WAY], y0 - 1, y1 + 1, name='Light holes')
    p.cut('xz', circle(0, P.MZ, 3.0), P.YM - 3, y1 + 1, name='Centre hole')
    p.cut('xz', circle(DOT[0], P.MZ + DOT[1], 1.0), y1 - .5, y1 + 1, name='Dot: at the top = hand closed')
    return p.done()


def motor_plate():
    """Holds the motor and spreads its heat into shell and air. The front heads of the motor screws stand 0.35 proud: they need the depth, the cam is 1.2 away"""
    p = Part('Motor Plate')
    L, y0, y1 = P.LUGS, P.YR, P.YR + P.MP_T
    p.ext('xz', hull([(0, P.MZ, 27.5), (*L[2], 5.4)]), y0, y1, NEW, name='Sheet')
    p.ext('xz', hull([(0, P.MZ, 18.0), (*L[0], 5.0), (*L[1], 5.0)]), y0, y1, JOIN, name='Two ears')
    p.fillet(p.edges(lambda e, b: b[4] - b[1] > 2.9 and b[3] - b[0] < 0.01 and abs(b[0]) > 9 and b[2] < 70), 4.0, 'Inside corners', must=False)
    p.cut('xz', [circle(k * P.A[0], P.A[1], 9.3) for k in (1, -1)], y0 - 1, y1 + 1, name='The hubs of the inner arms go past here')
    p.cut('xz', circle(0, P.MZ, 19.3), y0 - 1, y1 + 9, name='Bore, the motor disc turns in it')
    p.hole([(x, y1, z) for x, z in P.motor_holes(23.75, (15, 135, 255))], '-y', 2.9, 6, head=5.0, sink=0.0, name='M2.5 countersunk, motor')
    p.hole([(x, y1, z) for x, z in L], '-y', 3.4, 6, head=6.6, name='M3 countersunk, back shell')
    p.hole((P.RESISTOR[0], y1, P.RESISTOR[1]), '-y', 2.5, 6, name='M3 thread, spare place')
    return p.done()


def lever_plate(sink=False):
    """Roller at the lower end, front pivot pin in the middle, three M4 in the arm. Drawn as the right one, front to +y. Two equal pieces are ordered: turned over it is the left one.
    The three countersinks 90 degrees, dia 8.8, are cut by the builder, one plate from each side, only in front: the steel sleeves need the flat rear face. sink=True draws them, for the strength calculation"""
    p = Part('Lever Plate')
    a, b = P.LEV_Y
    e = lever_end()
    p.ext('xz', hull([(0, 0, 8.8), (*e, 6.6)]), a, b, NEW, name='Lever')
    p.ext('xz', rounded([(-7.1, 0), (5.3, 0), (5.3, P.LEV_END, 3), (-7.1, P.LEV_END, 3)]), a, b, JOIN, name='Shank in the arm')
    p.fillet(p.edges(lambda e, q: q[4] - q[1] > 3.9 and q[3] - q[0] < 0.01 and 2 < q[2] < 12), 3.0, 'Shank runs into the eye', must=False)
    for y in (a, b):
        p.chamfer(p.rim('y', y), 0.4, 'Soft edge', must=False)
    p.cut('xz', circle(0, 0, 4.0), a - 1, b + 1, name='Pivot pin 8, bonded')
    p.cut('xz', circle(*e, 2.5), a - 1, b + 1, name='Roller pin 5, bonded')
    if sink:
        p.hole([(P.LEV_X, b, z) for z in P.LEV_S], '-y', 4.4, 6, head=8.8, name='M4 countersunk')
    else:
        p.cut('xz', [circle(P.LEV_X, z, 2.2) for z in P.LEV_S], a - 1, b + 1, name='Three holes for M4, countersunk by hand')
    p.hole((0, b, P.COVER_SCREW), '-y', 2.05, 6, name='M2.5 thread, cover')
    return p.done()


def lever_plate_finished():
    return lever_plate(True)


def stop_strip():
    """Rubber (SBR or neoprene 60 to 70 Shore A) 1.6 x 4.4 x 7, self adhesive. Drawn round the origin as it sits in the groove end, opening toward -x"""
    p = Part('Stop Strip')
    r = P.GROOVE_W / 2
    p.ext('xz', sector(r - P.RUBBER, r - 0.01, 0, 32), -2.2, 2.2, NEW, name='Strip')
    return p.done()
