"""Own parts of the moving half of OLGA Rail, owner RAIL DRIVE. World frame, closed hand, RIGHT jaw and front half; the left side is the same part turned half a turn about Z.
Sizes: params.py. Designed, not built.

    Jaw           6061, milled, black anodised. One part number for both sides
    Hub           6061, turned
    Motor Plate   6061 or 5052, 3 mm, laser cut
    Deck          5052, 1.5 mm, laser cut, black
    Nose          PET-CF, standing on its end face (x = 36). Hides and holds the moving end of the springs
    Spring Plug   PET-CF, face with the insert on the bed. The coils are screwed onto it, whatever way they are wound
    Stop Closed, Stop Open      TPU 95A, flat on the bed, glued into the shell
"""
from fx import *
import params as P
import math

_b = lambda x0, y0, x1, y1, r=0: rect(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), r)


def jaw():
    """Jaw. Everything that takes force between finger and rail in one piece.
    How it is made (3 axis mill, stock 110 x 40 x 24, four set-ups, all in a normal vice). Order 4 pieces instead of 2: one piece then costs much less:
      1. lower side up, tool along z: whole outline, neck, space under the seat, lower face, M3 threads for the rack. 6 mm cutter, 22 deep. Corners r 3; under the seat r 1.5
      2. upper side up, held on the plate: top face, seat with cross groove and M5, wire groove, corner cut, round edges
      3. inner side up (y 14.9): eight countersunk holes, one long pocket with an 8 mm cutter
      4. back up (y 23.05): the two countersinks of the nose
    Without a finger sensor the wire groove can go."""
    p = Part('Jaw')
    (x0, x1), (z0, z1), (y0, y1), yn, R = P.JAW_X, P.JAW_Z, P.JAW_Y, P.NECK_Y1, P.JAW_R
    c = R['edge']
    p.ext('xy', rounded([(x0, y0, 1.0), (x1, y0), (x1, yn - c), (x1 - c, yn), (P.NECK_X0, yn), (P.NECK_X0, y1, R['root']), (x0, y1, 1.0)]),
          z0, z1, NEW, name='Plate and neck')
    p.cut('xz', [('M', (x0 - 1, z1 - P.JAW_CUT - 1)), ('L', (x0 + P.JAW_CUT + 1, z1 + 1)), ('L', (x0 - 1, z1 + 1)), ('L', (x0 - 1, z1 - P.JAW_CUT - 1))], y0 - 1, y1 + 1, name='Corner cut for the shoulder of the shell')
    # outside edges of the neck: round above, small below
    r = R['neck']
    p.cut('yz', [('M', (yn, z1)), ('L', (yn, z1 - r)), ('A', (yn - r * (1 - math.sqrt(.5)), z1 - r * (1 - math.sqrt(.5))), (yn - r, z1)), ('L', (yn, z1))], P.NECK_X0 - 1, x1 + 1, name='Neck, round edge')
    p.cut('yz', rounded([(yn + 1, z0 - 1), (yn + 1, z0 + c + 1), (yn - c - 1, z0 - 1)]), P.NECK_X0 - 1, x1 + 1, name='Neck, lower edge')
    # finger seat
    zs = z1 - P.SEAT_T
    p.ext('xy', rounded([(P.SEAT_X0, -P.SEAT_Y, 3.0), (x1, -P.SEAT_Y, R['end']), (x1, y0 + 1), (P.SEAT_X0, y0 + 1)]), zs, z1, JOIN, name='Finger seat')
    r = R['seat']
    k = r * (1 - math.sqrt(.5))
    p.ext('yz', [('M', (y0 + .5, zs + .5)), ('L', (y0 - r, zs + .5)), ('L', (y0 - r, zs)), ('A', (y0 - k, zs - k), (y0, zs - r)), ('L', (y0 + .5, zs - r)), ('L', (y0 + .5, zs + .5))], P.SEAT_X0, x1, JOIN, name='Round corner under the seat')
    c = R['corner']                                         # beside the seat, above the deck: room for a large one
    k = c * (1 - math.sqrt(.5))
    p.ext('xy', [('M', (P.SEAT_X0 + .5, y0 + .5)), ('L', (P.SEAT_X0 - c, y0 + .5)), ('L', (P.SEAT_X0 - c, y0)), ('A', (P.SEAT_X0 - k, y0 - k), (P.SEAT_X0, y0 - c)), ('L', (P.SEAT_X0 + .5, y0 - c)), ('L', (P.SEAT_X0 + .5, y0 + .5))],
          zs, z1, JOIN, name='Round corner beside the seat')
    p.hole([(x, P.RACK_SCREW_Y, z0) for x in P.RACK_HOLES], '+z', 2.5, 7.4, name='M3 thread, 6.5 deep, rack')
    # blocks
    p.hole([(x + s * P.BLK_HOLE[0], y0, P.RAIL_Z + t * P.BLK_HOLE[1]) for x in P.BLK_X for s in (1, -1) for t in (1, -1)], '+y', 3.4, 6.0, head=6.0, sink=0.0, name='M3 countersunk, blocks, heads stand 0.2 proud')
    k, xm = P.JAW_POCKET, sum(P.BLK_X) / 2
    p.cut('xz', slot(xm - k['x'], k['z'], xm + k['x'], k['z'], k['w']), y0 - 1, y1 - k['floor'], name='Pocket between the blocks, less weight')        # not through: chips from the channel would reach the rail
    # nose
    p.hole([(P.NOSE_SCREW[0], yn, z) for z in P.NOSE_SCREW[1]], '-y', 3.4, 8.2, head=6.2, sink=.2, name='M3 countersunk, nose')
    # finger
    p.hole((P.M5_X, 0, z1), '-z', 4.2, 8.0, head=5.4, sink=0.0, name='M5 thread, finger')
    w = 6.05
    p.cut('xy', slot(P.GROOVE_X, -20, P.GROOVE_X, P.SEAT_Y + .3, w), z1 - 2.2, z1 + 1, name='Cross groove for the key of the finger')
    # wires
    g = P.WIRE
    p.cut('xy', [slot(g['x'], g['y0'] + g['w'] / 2, g['x'], g['y'], g['w'])], z1 - g['d'], z1 + 1, name='Groove for four wires 1')
    p.cut('xy', [slot(g['x'], g['y'], P.NECK_X0 - 4, g['y'], g['w'])], z1 - g['d'], z1 + 1, name='Groove for four wires 2')
    return p.done()


def hub():
    """Hub between motor disc and pinion. The pinion is bonded on the stem with retaining compound (638), the three screws lie in it before and stay in it for good.
    A straight 1.5 mm key reaches them through the gaps between the teeth."""
    p = Part('Hub')
    h, (z0, z1, z2) = P.HUB, P.HUB_Z
    rb, zb = h['boss']
    rs, zs = h['shoulder']
    q = h['bore']
    p.turn(rounded([(q, zb), (rb, zb, 0.4), (rb, z0), (h['flange'], z0, 0.3), (h['flange'], z1, 0.4), (rs, z1), (rs, zs), (h['stem'], zs), (h['stem'], z2, 0.6), (q, z2)]), NEW, name='Hub')
    p.hole([(P.DISC_R * math.cos(math.radians(a)), P.DISC_R * math.sin(math.radians(a)), z1) for a in P.DISC_A], '-z', 2.8, 3.0, head=5.5, sink=0.0, name='M2.5 countersunk, motor disc, heads stand 0.1 proud')
    return p.done()


def motor_plate():
    """Motor Plate, 3 mm. Carries motor, hub and pinion, ties both shells together and takes the heat of the motor. Comes out through the foot as one unit.
    Laser cut, countersinks afterwards. The three M2.5 x 8 of the motor ring stand 0.25 proud, so they reach a little deeper into the motor."""
    p = Part('Motor Plate')
    m, (nx, ny), n = P.MP_MAX, P.MP_SCREW, P.MP_NOTCH
    x, y = m['x_far'], m['y']
    ym = m['y_mid'] - .3
    e, ye = P.MP_EAR
    bx, by, b2 = P.MP_BUMP
    q = [(bx, by, 2.0), (b2, y, 1.5), (nx - e, y, 1.5), (nx - e, ye, 1.2), (nx + e, ye, 1.2), (nx + e, y, 1.5), (x, y, 1.8), (x, ym + 5, 2.0), (m['x_mid'], ym, 2.0)]        # one quarter, from the middle of the front to the right
    u, v = P.MP_SCREWS[1]                                                # the front left quarter: its ear stands nearer to the middle, drawn from the middle outward
    yb = by - (-u - e - bx) / (b2 - bx) * (by - y)                      # where the ear meets the slope of the bump
    q0 = [(bx, by, 2.0), (-u - e, yb, 1.0), (-u - e, v + ye - ny, 1.2), (-u + e, v + ye - ny, 1.2), (-u + e, y, 1.2)] + q[6:]
    q = q + [(u, -v, r) for u, v, r in reversed(q)] + [(-u, -v, r) for u, v, r in q] + [(-u, v, r) for u, v, r in reversed(q0)]
    p.ext('xy', rounded([*q]), P.M_RING, P.MP_TOP, NEW, holes=[circle(0, 0, P.MP_BORE)], name='Plate')
    p.cut('xy', [slot(u, v, u, v + math.copysign(5, v), 2 * n) for u, v in P.MP_SCREWS], P.M_RING - 1, P.MP_TOP + 1, name='Open notches for the four M3')
    p.hole([(P.RING_R * math.cos(math.radians(a)), P.RING_R * math.sin(math.radians(a)), P.MP_TOP) for a in P.RING_A], '-z', 2.9, 4.0, head=5.0, sink=0.0, name='M2.5 countersunk, motor ring')
    p.cut('xy', circle(P.MP_MARK[0], y, P.MP_MARK[1]), P.M_RING - 1, P.MP_TOP + 1, name='Mark: the motor plug is on this side')
    p.hole((*P.RESISTOR, P.M_RING), '+z', 2.5, 4.0, name='Spare hole 2.5')
    return p.done()


def nose():
    """Nose, printed. A trough for the moving spring with a solid end. Two M3 from the back of the neck hold it, one M3 in its end face holds the springs.
    It also fills the window of the end wall when the hand is open."""
    p = Part('Nose')
    N = P.NOSE
    (x0, x1), (y0, y1), (z0, z1) = N['x'], N['y'], N['z']
    xs, zs = N['step']
    r = 6.65
    prof = rounded([(y0, z0, 1.2), (y1, z0, 1.2), (y1, z1, 1.2), (y0, z1, 1.2)])
    p.ext('yz', prof, x0, x1, NEW, name='Body')
    c, r1 = N['end']                                        # not on the side of the jaw: the inserts stand there
    for ax, v0, v1, w in (('xz', z0, z1, (y0 - 1, y1 + 1)), ('xy', y0, y1 + 9, (z0 - 1, z1 + 1))):
        q = p.tool('Soft end')
        q.ext(ax, rounded([(x0 - 1, v0), (x1 - c, v0, r1), (x1, v0 + c), (x1, v1 - c), (x1 - c, v1, r1), (x0 - 1, v1)]), *w, NEW, name='Soft end')
        p.combine(q, COMMON, 'End face, soft edge, 45 degrees from the bed')
    p.cut('xz', _b(x0 - 1, z0 - 1, xs, zs), y0 - 1, y1 + 1, name='Room over the pinion')
    p.cut('xz', _b(x0 - 1, z0 - 1, xs, P.SPR_Z), P.SPR_Y, y1 + 1, name='Room over the pinion, front corner')
    c = p.tool('Trough')
    ye, zc, xe = P.SPR_Y, P.SPR_Z, x1 - P.NOSE_END
    c.rod((x0 - 1, ye, zc), '+x', r, xe - x0 + 1, op=NEW)
    c.ext('xy', _b(x0 - 1, ye - r, xe, y1 + 1), zc, z1 + 1, JOIN, name='Open to the top')
    c.ext('xy', _b(x0 - 1, ye, xe, y1 + 1), P.NOSE['side'], zc + .1, JOIN, name='Open to the neck, no thin wall there')
    p.combine(c, CUT, 'Trough for the springs')
    p.hole((x1, ye, zc), '-x', 3.4, P.NOSE_END + 1, head=6.6, name='M3 countersunk, springs')
    p.hole([(P.NOSE_SCREW[0], y1, z) for z in P.NOSE_SCREW[1]], '-y', 4.1, 4.6, name='M3 insert, neck')
    return p.done()


def spring_plug():
    """Spring Plug, four of them. Own frame: axis +Z, face with the insert at z = 0, both springs hang on it toward +Z.
    The ridges are rings that stand out on one side only. So a coil finds its way from ring to ring there and can be screwed on, left or right wound."""
    p = Part('Spring Plug')
    q = P.PLUG
    r1, r2, l1, l2 = q['r1'], q['r2'], q['l1'], q['l2']
    p.spin([('M', (0, 0)), ('L', (r1 - .5, 0)), ('L', (r1, .5)), ('L', (r1, l1 - .4)), ('L', (r1 - .4, l1)), ('L', (r2, l1)), ('L', (r2, l1 + l2 - .5)), ('L', (r2 - .5, l1 + l2)), ('L', (0, l1 + l2)), ('L', (0, 0))], (0, 0, 0), '+z', NEW, name='Two steps')
    for r, h, s, z0, side in ((r1, q['h1'], q['p1'], 0.0, 1), (r2, q['h2'], q['p2'], l1, -1)):
        e = h / 2
        for k in range(1, q['turns'] + 1):                       # ring k is the ridge behind turn k
            z = z0 + k * s + (.1 if side > 0 else .2)
            z = min(z, z0 + (l1 if side > 0 else l2) - .25)
            t = .22                                             # half width of the crest
            p.spin([('M', (0, z - t - h)), ('L', (r - h * .1, z - t - h * 1.0)), ('L', (r + e, z - t)), ('L', (r + e, z + t)), ('L', (r - .1, z + t + (.0 if k == q['turns'] else h * .6))), ('L', (0, z + t + (.0 if k == q['turns'] else h * .6))), ('L', (0, z - t - h))],
                   (0, side * e, 0), '+z', JOIN, name='Ridge')
    p.hole((0, 0, 0), '+z', 4.0, 4.7, name='M3 insert')
    p.hole((0, 0, 4.0), '+z', 3.4, 9.0, name='Room for the screw')
    return p.done()


def deck():
    """Deck, 1.5 mm black aluminium. Keeps chips and fingers out of the drive. It slides in from the side through the slots of both end walls, a spring tongue at each end
    holds it. Out: push on one end. Any way round."""
    p = Part('Deck')
    x, y, c = P.DECK_X, P.DECK_Y, P.DECK_CLICK
    p.ext('xy', _b(-x, -y, x, y, 1.5), *P.DECK_Z, NEW, name='Sheet')
    ys = y - c['t'] - c['slit'] / 2
    p.cut('xy', [slot(s * (x - c['arm']), -s * ys, s * (x + 5), -s * ys, c['slit']) for s in (1, -1)], P.DECK_Z[0] - 1, P.DECK_Z[1] + 1, name='Slits beside the tongues')
    p.ext('xy', [circle(s * c['x'], s * c['y'], c['r']) for s in (1, -1)], *P.DECK_Z, JOIN, name='Bumps that click')
    return p.done()


def stop_closed():
    """Stop Closed: rubber, 2.0 thick (10 layers), glued on the inside of the left end wall where it is thicker (END_PAD). The end of the jaw plate meets it 0.8 mm after the pads have met.
    When it is sanded: not below 1.9."""
    p = Part('Stop Closed')
    q = P.STOP_CLOSED
    p.ext('yz', _b(q['y'][0], q['z'][0], q['y'][1], q['z'][1], 0.8), -P.END_IN + P.END_PAD + .1, P.STOP_CLOSED_X, NEW, name='Rubber')
    return p.done()


def stop_open():
    """Stop Open: rubber, glued into a pocket of the right end wall. The end of the rack meets it 0.3 mm after 140 mm."""
    p = Part('Stop Open')
    q = P.STOP_OPEN
    p.ext('yz', _b(q['y'][0], q['z'][0], q['y'][1], q['z'][1], 0.8), P.STOP_OPEN_X, q['x1'], NEW, name='Rubber')
    p.chamfer(p.edges(lambda e, b: abs(b[0] - q['x1']) < .01 and abs(b[3] - q['x1']) < .01), 0.6, 'Fits into the round corners of the pocket')
    return p.done()


ALL = (jaw, hub, motor_plate, nose, spring_plug, deck, stop_closed, stop_open)
if __name__ == '__main__':
    for f in ALL:
        f()
