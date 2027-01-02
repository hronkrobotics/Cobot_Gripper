"""Moving parts of OLGA Iris, and the two metal parts of the motor unit. Arm, Sector and Finger Sleeve are drawn in the arm frame: pivot = Z axis, finger at x = +45, heights = world.
Sizes: params.py.

    Arm             PET-CF, flat top on the bed, three equal ones
    Sector          PET-CF, its top face on the bed, sleeve upward, three equal ones
    Finger Sleeve   TPU 95A, orange, round tip on the bed, three equal ones
    Hub             6061, turned, the same part as in OLGA Rail
    Motor Plate     6061 or 5052, 3 mm, laser cut
"""
import math

from fx import *
from gear2d import sector as toothed
import params as D

_polar = lambda r, a: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))


def arm():
    """Arm. A round neck goes through the upper bearing, three ribs under it turn the sector. The steel core of the pivot reaches up into it, one M6 from above clamps everything"""
    p = Part('Arm')
    z0, z1 = D.ARM_Z
    p.ext('xy', D.blade(), z0, z1, NEW, name='Blade')
    p.chamfer(p.rim('z', z1), D.ARM_EDGE[0], 'Upper edge, 45 degrees off the bed')
    p.chamfer(p.rim('z', z0), D.ARM_EDGE[1], 'Lower edge')
    (ra, rb), ze, zs = D.NECK, D.NECK_END, D.TOP_BRG[1]
    k = D.KEY
    p.turn(rounded([(0, zs), (ra, zs), (ra, z0 + .5), (0, z0 + .5)]), JOIN, name='Neck, carries the inner ring of the bearing')
    p.turn(rounded([(0, ze), (rb - .5, ze), (rb, ze + .5), (rb, zs + .5), (0, zs + .5)]), JOIN, name='Neck in the bearing')
    p.ext('xy', [move(rect(k['r'][0], -k['w'] / 2, k['r'][1], k['w'] / 2), rot=a) for a in k['a']], ze - k['h'], ze + .5, JOIN, name='Three ribs that turn the sector')
    c, m = D.CORE, D.M6
    p.cut('xy', hexagon(0, 0, c['af'] + c['play']), ze - 5, D.PIVOT_Z + c['l'] + c['gap'], name='Hexagon for the steel core of the pivot')
    p.hole((0, 0, z1), '-z', m['d'], 8.0, head=m['head'], sink=m['sink'], name='M6 countersunk, pivot')
    p.cut('xy', hexagon(D.L, 0, c['af'] + c['play'], D.CORE_TURN), D.CORE_Z, z1 + 1, name='Hexagon socket for the finger')
    p.hole((D.L, 0, z0), '+z', m['d'], D.CORE_Z - z0 + .5, head=m['head'], sink=m['sink'], name='M6 countersunk, finger')
    return p.done()


def sector():
    """Sector. Toothed part of a gear with 42 teeth, module 1.5, with the lower half of the pivot"""
    p = Part('Sector')
    z0, z1 = D.SEC_Z
    p.ext('xy', toothed(D.M, D.ZS, D.SEC_FIRST, D.SEC_SPACES, D.THIN, D.SEC_HUB, D.ROOT), z0, z1, NEW, name='Teeth and web')
    (rs, rb, rl), zb, ze, zl = D.SHAFT, D.LOW_BRG[1], D.SLEEVE_Z, D.LOW_BRG[0] - .4
    p.turn(rounded([(0, ze), (rl - .5, ze), (rl, ze + .5), (rl, zl), (rb, zl + rb - rl), (rb, zb), (rs, zb), (rs, z0 + 4), (0, z0 + 4)]), JOIN, name='Lower half of the pivot')
    p.cut('xy', circle(0, 0, D.SPR_ROOM), z0 - 1, D.SPR_TOP, holes=[circle(0, 0, rs)], name='Room for the last turn of the spring')
    a, b = D.leg_up()
    p.cut('xy', move(rect(-D.LEG_W / 2, -.5, D.LEG_W / 2, D.LEG_REACH, 1.0), *a, rot=b - 90), z0 - 1, D.SPR_TOP, name='Groove for the upper leg of the spring')
    a, b = D.GROOVE
    p.turn(rounded([(a, z1 + 1), (a, z1), ((a + b) / 2, z1 - (b - a) / 2), (b, z1), (b, z1 + 1)]), CUT, name='V groove, only the inner ring of the bearing touches')
    k = D.KEY
    w = k['w'] / 2 + k['play']
    p.cut('xy', [move(rect(k['r'][0] - 1.6, -w, k['r'][1] + .6, w), rot=q) for q in k['a']], z1 - k['h'] - .1, z1 + 1, name='Grooves for the ribs of the arm')
    c, m, zc = D.CORE, D.M6, D.PIVOT_Z - D.CORE['gap']
    p.cut('xy', hexagon(0, 0, c['af'] + c['play']), zc, z1 + 1, name='Hexagon for the steel core')
    p.turn(rounded([(0, zc - 2), (3.0, zc - 2), (c['af'] / 2, zc), (c['af'] / 2, zc + .1), (0, zc + .1)]), CUT, name='Cone at its end, prints without support')
    p.hole((0, 0, ze), '+z', m['d'], zc - ze, head=m['head'], sink=m['sink'], name='M6 countersunk, holds the steel core')
    q = D.ZERO
    p.cut('xy', circle(*_polar(q['r'], -q['phi']), q['d'] / 2), z0 - 1, z1 - 6.0, name='Hole for the pin that holds the wound spring')
    r = D.RS + D.M
    p.turn([('M', (r - .8, z0 - .2)), ('L', (r + 1, z0 - .2)), ('L', (r + 1, z0 + 1.8)), ('L', (r - .8, z0)), ('L', (r - .8, z0 - .2))], CUT, name='Slanted tips, the pinion finds its way in from below')
    return p.done()


def finger_sleeve():
    """Finger Sleeve, soft. Pushed over the hexagon standoff, 0.2 tight"""
    p = Part('Finger Sleeve')
    z0, z1, r, e = D.ARM_Z[1], D.TIP_Z, D.FINGER_R, D.SLEEVE['edge']
    k = e * (1 - math.sqrt(.5))
    p.turn([('M', (0, z0)), ('L', (r - .4, z0)), ('L', (r, z0 + .4)), ('L', (r, z1 - e)), ('A', (r - k, z1 - k), (r - e, z1)), ('L', (0, z1)), ('L', (0, z0))], NEW, at=(D.L, 0), name='Round finger')
    p.cut('xy', hexagon(D.L, 0, D.CORE['af'] - D.SLEEVE['tight'], D.CORE_TURN), z0 - 1, D.CORE_Z + D.CORE['l'], name='Hexagon hole')
    return p.done()


def hub():
    """Hub between motor disc and pinion, like the one of OLGA Rail but 4 mm longer. The pinion is bonded on the stem with retaining compound (638), the three screws lie in it before and stay in it for good.
    A straight 1.5 mm key reaches them through the gaps between the teeth."""
    p = Part('Hub')
    h, (z0, z1, z2) = D.HUB, D.HUB_Z
    rb, zb = h['boss']
    rs, zs = h['shoulder']
    q = h['bore']
    p.turn(rounded([(q, zb), (rb, zb, 0.4), (rb, z0), (h['flange'], z0, 0.3), (h['flange'], z1, 0.4), (rs, z1), (rs, zs), (h['stem'], zs), (h['stem'], z2, 0.6), (q, z2)]), NEW, name='Hub')
    p.hole([(*_polar(D.DISC_R, a), z1) for a in D.DISC_A], '-z', 2.8, 3.0, head=5.5, sink=0.0, name='M2.5 countersunk, motor disc, heads stand 0.1 proud')
    return p.done()


def motor_plate():
    """Motor Plate, 3 mm. Motor, hub and pinion hang on it and go up into the body through the foot as one unit, last of all. Laser cut, countersinks afterwards"""
    p = Part('Motor Plate')
    z0, z1 = D.M_RING, D.MP_TOP
    p.ext('xy', D.motor_plate_outline(), z0, z1, NEW, holes=[circle(0, 0, D.MP_BORE)], name='Plate')
    p.hole([(*_polar(D.RING_R, a), z1) for a in D.RING_A], '-z', 2.9, 4.0, head=5.0, sink=0.0, name='M2.5 countersunk, motor ring')
    p.hole([(*_polar(r, a), z0) for r, a in D.MP_EARS], '+z', 3.4, 4.0, name='M3, body, screws from below')
    p.cut('xy', circle(*_polar(*D.MP_MARK[:2]), D.MP_MARK[2]), z0 - 1, z1 + 1, name='Mark: the motor plug is on this side')
    return p.done()


ALL = (arm, sector, finger_sleeve, hub, motor_plate)
if __name__ == '__main__':
    for f in ALL:
        f()
