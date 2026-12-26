"""Printed body of OLGA Link, owner BODY. World frame, closed hand. Designed, not built.

    Front Shell   PET-CF, y = +36 on the bed. Plain outside, holds the front pivots. Its two lower ends run back beside the robot plate, the front pair of side screws goes through them
    Back Shell    PET-CF, y = -36 on the bed. Holds rear pivots, motor plate, board, cable, and sits on the robot plate
    Rear Door     PET-CF, y = -36 on the bed. Off with two screws: board and motor come out to the rear
    Rim Guard     TPU, y = +24 on the bed. Pressed in from above between the open arms: no chip falls on the cam
No supports: outside edges start at 45 degrees, all rooms are open to the parting line."""
import math

from fx import *
import olga_shared as S
import params as D
import params_body as P

DEG = math.pi / 180


# ================================================================ helpers
def arc(r, a0, a1, c, n=2):
    """points on a circle round c = (x, z), angles in degrees from +x"""
    return [(c[0] + r * math.cos(DEG * (a0 + (a1 - a0) * k / n)), c[1] + r * math.sin(DEG * (a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def box(x0, z0, x1, z1):
    return rect(min(x0, x1), z0, max(x0, x1), z1)


def envelope(p, y0, y1, face, up):
    """outside shape of one shell. Edge: 45 degrees off the bed, a big round to the side, a small one to the face. The foot is cut flat"""
    c, big, small = P.EDGE if up > 0 else P.EDGE_REAR
    p.ext('xz', rounded(P.outline()), y0, y1, NEW, name='Body')
    p.chamfer(p.rim('y', face), c, 'Outside edge, 45 degrees')
    ya = face - up * c
    p.fillet(p.edges(lambda e, b: abs(b[1] - ya) < 1e-3 and abs(b[4] - ya) < 1e-3 and b[5] > 0), big, 'Outside edge, big round')
    p.fillet(p.rim('y', face), small, 'Outside edge, small round', must=False)
    p.cut('xy', rect(-80, -60, 80, 60), -60, S.FOOT_Z0, name='Foot cut flat')


def room(p, y0, y1):
    """hollow of a shell between the inside of its cheek and the parting line, open above the sill"""
    c = p.tool('Room inside')
    c.ext('xz', rounded(P.cavity()), y0, y1, NEW, name='Room inside')
    c.ext('xz', box(-90, P.SILL, 90, 130), y0, y1, JOIN, name='Way out for the arms')
    p.combine(c, CUT, 'Room inside')
    y = y1 if y1 > 25 else y0                                            # face of the cheek
    p.fillet(p.edges(lambda e, b: abs(b[1] - y) < .01 and abs(b[4] - y) < .01 and b[2] > P.SILL - .01 and b[5] > P.SILL + 1), P.TOP_R, 'Upper edge of the cheek, easy to wipe')


def wedge(r_low, d=0.0, z1=None, z0=None):
    """outline of the crown, moved in by d: its sides follow the inner arms of the closed hand, 0.8 away"""
    z0, z1 = z0 or P.CROWN_Z0, (z1 or P.TOP_Z) - d
    r = r_low + d
    x0, x1 = P.crown_edge(z0) - d, P.crown_edge(z1) - d
    zb = P.MZ + math.sqrt(r * r - x0 * x0)
    z0 = max(z0, zb)
    m = (0, P.MZ + r)
    return [('M', (x0, z0)), ('L', (x1, z1)), ('L', (-x1, z1)), ('L', (-x0, z0)), ('L', (-x0, zb - .01)), ('A', m, (x0, zb - .01)), ('L', (x0, z0))]


def crown_edges(c):
    c.fillet(c.edges(lambda e, b: b[4] - b[1] > 4 and b[2] > P.TOP_Z - .01 and abs(b[3] - b[0]) < .01), P.TOP_R, 'Upper edges of the crown, easy to wipe')


def seats(p, face, into):
    """seats of the four 688 bearings, open to the inside, skin closed to the outside"""
    p.hole([(x, face, z) for x, z in P.PIV], into, 2 * P.BRG_R, P.BRG_D, name='Seat of a 688 bearing')
    s = 1 if into == '+y' else -1
    p.hole([(x, face + s * P.BRG_D, z) for x, z in P.PIV if s < 0 or abs(x) > 40], into, 2 * P.BRG_FREE, 0.45, out=0.1, name='Free of the inner ring')
    if s > 0:
        p.hole([(x, face + s * P.BRG_D, z) for x, z in P.PIV if abs(x) < 40], into, 2 * P.BRG_FREE, 0.45, out=0.1, name='Free of the inner ring, front skin 1.15')
        p.hole([(x, face + s * P.BRG_D, z) for x, z in P.PIV if abs(x) < 40], into, 9.0, 0.75, out=0.1, name='Free of the pin, front skin 0.85')


def lip(p, y0, y1, op, d0, d1, z0):
    """lip along the parting line on both side walls"""
    t = p.tool('Lip')
    t.ext('xz', rounded(P.outline(d0)), y0, y1, NEW, holes=[rounded(P.outline(d1))], name='Lip')
    t.ext('xz', box(-80, z0, 80, P.SILL - 3.0), y0 - 1, y1 + 1, COMMON, name='Side walls only')
    p.combine(t, op, 'Lip along the parting line' if op == JOIN else 'Groove for the lip')


def hub_room(p, s, y_open, y_wall, to_open):
    """round room for the hub of an outer arm, 1.5 round at the cheek so that the corner does not crack"""
    l, r = abs(y_open - y_wall), P.HUB_FREE
    p.spin(rounded([(0, 0, 0), (r, 0, 1.5), (r, l, 0), (0, l, 0)]), (s * D.B[0], y_wall, D.B[1]), to_open, CUT, 'Room for the hub of the outer arm')


def tab(g=0.0):
    """side view (y, z) of the lower end of the front shell that carries the front side screws, g = gap all round. Its upper inside corner is round, the load goes round it"""
    t = P.TAB
    y0, z1, y1 = t['y'] - g, t['z'] + g, P.Y0 + 1
    c = P.Y0 - g
    return rounded([(y0, -1, 0), (y1, -1, 0), (y1, z1 + t['r_in'] + 1, 0), (c, z1 + t['r_in'] + 1, 0), (c, z1, t['r_in'] - g), (y0, z1, t['r'] + g)])


def seam(p):
    """small chamfer on the outside edge of the parting line, all the way down round the lower ends. Two parts that do not meet perfectly then still show one clean line"""
    y, x = P.Y0, P.FOOT_X
    side = lambda b: (abs(b[1] - y) < .01 and abs(b[4] - y) < .01 and max(abs(b[0]), abs(b[3])) > x + .01) or (abs(abs(b[0]) - x) < .01 and abs(b[3] - b[0]) < .01 and b[4] < y + .01)
    p.chamfer(p.edges(lambda e, b: side(b) and b[5] > 1), P.SEAM, 'Small chamfer along the parting line')


# ================================================================ front shell
def front_shell():
    p = Part('Front Shell')
    y0, cf, back = P.Y0, P.CF, P.YF - P.SKIN
    envelope(p, y0, P.YF, P.YF, 1)
    room(p, y0 - 1, cf)
    c, t = p.tool('Lower ends'), P.TAB
    for s, op in ((1, NEW), (-1, JOIN)):
        c.ext('yz', tab(), *sorted((s * (P.IN_X - 1), s * P.FOOT_X)), op, name='Lower end beside the robot plate, it carries the front side screw')
    c.cut('xy', rect(-80, -60, 80, 60), -60, S.FOOT_Z0, name='Foot cut flat')
    p.combine(c, JOIN, 'Lower ends of the front shell')
    seam(p)
    # thin front wall, then ribs: bosses of the pivots, crown, legs of the crown down to the foot
    q = P.offset(P.cavity(), 2.4)
    p.cut('xz', rounded([(x, max(z, 15.0) if z < 15 else z, r) for x, z, r in q[:3]] + [(q[2][0], 90, 6), (-q[2][0], 90, 6)] + [(x, max(z, 15.0) if z < 15 else z, r) for x, z, r in q[-3:]]), cf - 0.5, back, name='Thin front wall')
    for s in (1, -1):
        a, b = (s * D.A[0], D.A[1]), (s * D.B[0], D.B[1])
        x, z = P.SHOULDER[0]
        c = p.tool('Shoulder')
        c.ext('xz', hull([(*a, 10.8), (*b, 10.8)]), cf, back + .5, NEW, name='Boss of the pivots')
        c.ext('xz', hull([(*a, 10.8), (*b, 10.8), (s * x, z, 7.0), (s * (P.SH_X - 6.5), 70.0, 3.5), (s * (x - .6), z - 10.5, 3.0)]), cf, back + .5, JOIN, name='Solid shoulder under the pivots')
        c.cut('xy', [('M', (s * 54.0, back + 1)), ('L', (s * 70.0, back + 1)), ('L', (s * 70.0, cf - 1)), ('L', (s * 58.4, cf - 1)), ('L', (s * 54.0, back + 1))], 50, 100, name='Stays inside the soft edge')
        p.combine(c, JOIN, 'Shoulder under the pivots')
        p.ext('xz', slot(s * 22.0, 74.0, s * 33.0, 14.0, 2.6), cf, back + .5, JOIN, name='Leg')
        p.ext('xz', hull([(s * 15.5, 89.5, 1.0), (s * 19.5, 89.5, 1.0), (s * 19.5, 84.0, 1.0), (s * 17.0, 83.0, 1.0)]), cf, back + .5, JOIN, name='No pocket between crown and pivot')
        p.ext('xz', hull([(s * 10.0, 86.3, 1.0), (s * 16.5, 84.0, 1.0), (s * 17.5, 76.5, 1.0)]), 28.2, back + .5, JOIN, name='Gusset between crown and pivot')
        p.ext('xz', slot(s * 30.0, 33.0, s * 46.0, 70.0, 2.6), cf, back + .5, JOIN, name='Leg to the shoulder')
    p.ext('xz', slot(-30, 40.0, 30, 40.0, 2.6), cf, back + .5, JOIN, name='Cross rib')
    c = p.tool('Crown')
    c.ext('xz', wedge(P.CROWN_R, z0=84.0), P.CROWN_YF, back + .5, NEW, name='Crown, front half')
    crown_edges(c)
    c.cut('xz', wedge(P.CROWN_R, 2.4, z0=84.0), P.CROWN_YF - 1, back - 2.4, name='Hollow of the crown')
    c.ext('xz', box(-9.5, P.TOP_Z - 1.1, 9.5, P.TOP_Z), P.CROWN_YF - P.LIP, P.CROWN_YF + 1, JOIN, name='Small lip that holds the rim guard')
    e = p.tool('Outside shape')
    envelope(e, y0, P.YF, P.YF, 1)
    c.combine(e, COMMON, 'Crown follows the soft edge')
    p.combine(c, JOIN, 'Crown, front half')
    # posts at the shoulders, they reach into the back shell
    for x, z in P.SHOULDER:
        s = 1 if x > 0 else -1
        p.ext('xz', hull([(x, z, P.POST_R - .4), (x - s * .6, z - 8.6, 2.0), (x + s * 3.4, z - 8.6, 1.0), (s * (P.SH_X - 4.3), z - 4, 1), (s * (P.SH_X - 2.8), z + 5.5, 1), (x - s * 2.6, z + 5.5, 1)]), y0, cf, JOIN, name='Web of the shoulder post')
        p.ext('xz', hull([(x, z, P.POST_R - .4), (s * (P.SH_X - 7.6), z - 2, 2), (s * (P.SH_X - 7), z + 2.5, 2)]), cf - .5, back + .5, JOIN, name='Web, narrow at the soft edge')
        p.ext('xz', circle(x, z, P.POST_R), P.POST_Y, cf + .3, JOIN, name='Shoulder post')
        p.spin(rounded([(0, -.3), (P.POST_R + 3.5, -.3), (P.POST_R + 3.5, 0), (P.POST_R + .2, 3.3), (0, 3.3)]), (x, cf, z), '-y', JOIN, 'Cone at the root of the post')
    # rooms for cam, arm hubs, bearings
    p.cut('xz', circle(0, P.MZ, P.CAM_ROOM), P.POST_Y - 1, P.CAM_Y1, name='Room for the cam')
    for s in (1, -1):
        # the root of the shoulder post carries every push from the side: web beside the lever plate (0.8 in front of the cam), thicker cheek in front of the lever plate
        p.ext('xz', hull([(s * 44.7, 56.0, 1.2), (s * 42.3, 69.7, 2.5), (s * 50.0, 71.5, 1.0), (s * 50.0, 56.0, 1.2)]), 23.0, cf + .5, JOIN, name='Web of the shoulder, beside the lever plate')
        p.ext('xz', hull([(s * 42.0, 57.5, 2.0), (s * 36.0, 64.0, 2.0), (s * 37.0, 71.5, 2.0), (s * 50.0, 71.5, 1.0), (s * 50.0, 56.5, 1.5)]), 28.0, cf + .5, JOIN, name='Thicker cheek below the pivots')
        # smaller than HUB_FREE and longer to the outside: 0.5 to the arm over the whole stroke, a 688 bearing still goes through, and it no longer cuts into the root of the post
        p.cut('xz', hull([(s * D.B[0], D.B[1], P.HUB_FRONT), (s * (D.B[0] + 2.9), D.B[1] + .5, P.HUB_FRONT)]), P.POST_Y - 1, cf, name='Room for the hub of the outer arm')
    seats(p, cf, '+y')
    p.hole([(x, P.POST_Y, z) for x, z in P.SHOULDER], '+y', 4.0, 6.2, name='M3 insert, shoulder')
    # foot
    S.foot_pocket(p, P.BOARD_Y, y=(t['y'], cf + .2))
    for s in (1, -1):
        p.cut('yz', rect(t['y'] - 1, S.LEDGE_TOP, y0, 30), *sorted((s * 30, s * P.IN_X)), name='Room for the board and its rails')
        p.ext('xy', rect(min(s * 34.0, s * 34.7), 10.6, max(s * 34.0, s * 34.7), 16.4), S.LEDGE_TOP - .3, S.BOARD_TOP - S.BOARD['t'] + .1, JOIN, name='Crush rib under the board')
    c, x, q = p.tool('Rails over the board'), S.RAIL_X, S.XW - S.RAIL_X    # they hold the front edge of the board down. 45 degrees at the side of the bed
    for s, op in ((1, NEW), (-1, JOIN)):
        c.ext('xy', [('M', (s * x, 9.6)), ('L', (s * x, y0)), ('L', (s * S.XW, y0 + q)), ('L', (s * S.XW, 9.6)), ('L', (s * x, 9.6))], S.BOARD_TOP + .1, S.BOARD_TOP + 5, op, name='Rail')
    c.ext('yz', tab(), -39, 39, COMMON, name='Not higher than the lower end')
    p.combine(c, JOIN, 'Rails over the board')
    S.side_screws(p, y=S.SIDE_Y[:1], strip=True)
    t = P.TONGUE
    lip(p, y0 - t['y'], y0 + .5, JOIN, *t['d'], t['z'][0])
    p.cut('xz', circle(0, P.MZ, P.CAM_ROOM), P.POST_Y - 1, P.CAM_Y1, name='Lip clear of the cam')
    p.word('OLGA', (0, P.YF, P.WORD_Z), '+y', P.WORD_H)
    return p.done()


# ================================================================ back shell
def back_shell():
    p = Part('Back Shell')
    yb, y0, cb, wall = P.YB, P.Y0, P.CB, P.YB + P.SKIN
    door_y = yb + P.DOOR_T + 0.1
    envelope(p, yb, y0, yb, -1)
    room(p, cb, y0 + 1)
    for s in (1, -1):
        p.cut('yz', tab(P.TAB['c']), *sorted((s * 31.0, s * 41.0)), name='Room for the lower end of the front shell')
    seam(p)
    # crown with the post of the motor plate
    c = p.tool('Crown')
    c.ext('xz', wedge(P.CROWN_R), cb - .5, P.CROWN_YB, NEW, name='Crown, rear half')
    crown_edges(c)
    c.cut('xz', wedge(P.CROWN_R, 2.4), cb + .5, P.CROWN_YB + 1, name='Hollow of the crown')
    x, z = P.LUGS[2]
    y1 = D.YR
    c.ext('yz', [('M', (y1, P.TOP_Z - 1)), ('L', (y1, z - 6.5)), ('L', (y1 - 8.5, z - 6.5)), ('L', (y1 - 8.5 - (P.TOP_Z - 1 - z + 6.5), P.TOP_Z - 1)), ('L', (y1, P.TOP_Z - 1))], x - 4.6, x + 4.6, JOIN, name='Post of the motor plate, 45 degrees off the roof')
    c.cut('xz', hull([(0, P.MZ, 28.0), (x, z, 5.8)]), D.YR, P.CROWN_YB + 1, name='Room for the ear of the motor plate')
    c.ext('xz', box(-9.5, P.TOP_Z - 1.1, 9.5, P.TOP_Z), P.CROWN_YB - 1, P.CROWN_YB + P.LIP, JOIN, name='Small lip that holds the rim guard')
    e = p.tool('Outside shape')
    envelope(e, yb, y0, yb, -1)
    c.combine(e, COMMON, 'Crown follows the soft edge')
    p.combine(c, JOIN, 'Crown, rear half')
    # thin rear wall beside the door
    for s in (1, -1):
        p.cut('xz', rounded([(s * 32.4, 43.5, 3), (s * 43.5, 42.5, 3), (s * (P.SH_X - 6.6), 57.0, 5), (s * (P.SH_X - 6.6), 66.0, 3), (s * 40.5, 67.4, 4), (s * 32.8, 62.5, 3)]), wall, cb + .5, name='Thin rear wall')
    # tubes round the shoulder screws, sockets for the posts of the front shell
    for x, z in P.SHOULDER:
        s = 1 if x > 0 else -1
        r = P.POST_R + 1.6
        p.ext('xz', hull([(x, z, r), (s * (P.SH_X - 4), z - 5, 1), (s * (P.SH_X - 2.2), z + 3.4, 1)]), P.POST_Y - 3, y0, JOIN, name='Socket block at the shoulder')
        p.spin(rounded([(0, 0), (r - .2, 0), (3.6, -8), (0, -8)]), (x, P.POST_Y - 2.9, z), '+y', JOIN, 'Cone under the socket')
        p.ext('xz', circle(x, z, 3.7), wall - .5, P.POST_Y, JOIN, name='Tube round the shoulder screw')
        p.ext('xz', hull([(x, z, 1.3), (s * (P.SH_X - 2.2), z, 1.3)]), cb - .5, P.POST_Y, JOIN, name='Rib from the tube to the side wall')
        p.ext('xz', hull([(x, z, P.POST_R + 1.6), (s * (P.SH_X - 7.6), z - 2, 2), (s * (P.SH_X - 7), z + 2.5, 2)]), wall - .5, cb + 2, JOIN, name='Seat of the screw head')
    p.cut('xz', circle(0, P.MZ, P.CAM_ROOM), P.CAM_Y0, y0 + 1, name='Room for the cam')
    for s in (1, -1):
        hub_room(p, s, y0 + 1, cb, '+y')
    p.hole([(x, y0, z) for x, z in P.SHOULDER], '-y', 2 * P.POST_R + .3, y0 - P.POST_Y + .2, name='Socket of the shoulder post')
    for x, z in P.SHOULDER:
        p.ext('xz', [circle(x + (P.POST_R + .5) * math.cos(DEG * q), z + (P.POST_R + .5) * math.sin(DEG * q), .55) for q in ((40, 140, 270) if x > 0 else (140, 40, 270))], P.POST_Y - .3, y0 - 1.5, JOIN, name='Three crush ribs: the post sits without play')
    # lugs of the motor plate on the side walls
    for s in (1, -1):
        x, z = s * P.LUGS[0][0], P.LUGS[0][1]
        c = p.tool('Lug')
        c.ext('xz', hull([(x, z, 5.2), (s * 44.5, z - 10, 1), (s * 57.0, z + 17, 1)]), D.YR - 28, D.YR, NEW, name='Lug of the motor plate')
        c.ext('xz', hull([(x, z, 6.4), (s * 44.5, z - 10, 1), (s * 43.5, z + 8.0, 3.0), (s * 47.5, z + 8.0, 2.5)]), D.YR - 22, D.YR, JOIN, name='Wide pad and root of the lug')
        c.cut('xy', rounded([(s * 30, D.YR - 29), (s * 62, D.YR - 29), (s * 62, D.YR - 28.6), (s * 57.5, D.YR - 28.6), (s * 33.4, D.YR - 4.5), (s * 30, D.YR - 4.5)]), z - 25, z + 25, name='45 degrees under the lug')
        c.ext('xz', rounded(P.outline(1.2)), 0 - 20, 20, COMMON, name='Lug stays inside the side wall')
        p.combine(c, JOIN, 'Lug of the motor plate')
    p.cut('xz', [circle(*q, 5.6) for q in P.LUGS[:2]], D.YR, y0 + 1, name='Room and way in for the ears of the motor plate')
    w = P.WIRES                                                         # tie point: the motor wires cross under the motor, they must stay away from the cam in front
    x0, x1, y1, (z0, z1) = w['x'], P.IN_X + 1.6, w['y'], w['z']
    c = p.tool('Tie point')
    c.ext('xy', [('M', (x0, y1)), ('L', (x0, y1 - 3.5)), ('L', (x1, y1 - 3.5 - (x1 - x0))), ('L', (x1, y1)), ('L', (x0, y1))], z0, z1, NEW, name='Wedge for the motor wires')
    c.cut('xy', rect(x0 + 1.4, y1 - 3.5, x0 + 4.8, y1 - 1.7), z0 - 1, z1 + 1, name='Slot for a cable tie')
    p.combine(c, JOIN, 'Tie point of the motor wires')
    x, z = P.CABLE
    p.cut('xz', box(x + 3, z - 6.2, x + 9.5, z - .8), cb - .6, cb + .5, name='Room for the cable tie')
    # pivots
    p.cut('xz', rounded(P.door(P.DOOR_GAP)), yb - 1, door_y, name='Seat of the door')
    p.chamfer(p.edges(lambda e, b: abs(b[1] - yb) < .01 and abs(b[4] - yb) < .01 and b[5] < P.HOOK['z'] + 2 and max(abs(b[0]), abs(b[3])) < P.DOOR_X + 1 and b[5] - b[2] > .5), P.SEAM, 'Small chamfer round the door')
    p.cut('xz', rounded(P.door(-.55)), door_y - .1, door_y + .6, name='Step, so that the ledge prints without support')
    seats(p, cb, '-y')
    # ways out to the rear. The motor passes the inner bearings with no room for a wall: their seats are open there, over 70 degrees
    p.cut('xz', rounded(P.door(-P.DOOR_OUT)), yb - 1, cb + 1.5, name='Way out for the motor')
    p.cut('xz', rect(-P.IN_X, -30, P.IN_X, 33.2), yb - 1, cb + 1.5, name='Way out for the board, as wide as the foot allows')
    p.cut('xz', [slot(s * D.A[0], D.A[1], s * D.A[0] * .5, P.MZ + (D.A[1] - P.MZ) * .5, 4.8) for s in (1, -1)], cb - P.BRG_D, cb + .5, name='Seats open to the motor')
    t = P.HOOK
    p.cut('yz', [('M', (door_y - .1, 84.0)), ('L', (cb + .5, 84.0)), ('L', (cb + .5, t['z'] + .6 - (cb + .5 - door_y - .2))), ('L', (door_y + .2, t['z'] + .6)), ('L', (door_y - .1, t['z'] + .6)), ('L', (door_y - .1, 84.0))], -t['x'] - .4, t['x'] + .4, name='Slot for the tongue of the door, roof 45 degrees')
    # foot, board, cable, screws
    S.foot_pocket(p, P.BOARD_Y, y=(door_y, y0))
    S.board_seat(p, P.BOARD_Y, y=(door_y, y0))
    for s in (1, -1):                                                   # everything that begins behind the door grows out of the wall with 45 degrees
        a, x = s * 32.0, s * (P.IN_X + .01)
        p.cut('xy', [('M', (a, door_y - 1)), ('L', (x, door_y - 1)), ('L', (x, door_y)), ('L', (a, door_y + abs(x - a))), ('L', (a, door_y - 1))], S.LEDGE_Z - 1.1, 19, name='Ledge and rail begin with 45 degrees')
        p.cut('xy', [('M', (a, cb + 1)), ('L', (x, cb + 1)), ('L', (x, cb + 1.4)), ('L', (a, cb + 1.4 + abs(x - a))), ('L', (a, cb + 1))], -1, S.LEDGE_Z - 1.05, name='Corner of the skirt begins with 45 degrees')
    S.usb_window(p, P.BOARD_Y)
    S.cable_exit(p, P.CABLE, y_out=yb, wall=P.SKIN)
    x, z = P.CABLE
    p.spin(rounded([(0, -.3), (4.5, -.3), (4.5, 0), (2.65, 1.85), (0, 1.85)]), (x, yb + P.SKIN + 1.9, z), '+y', CUT, 'Saddle begins with 45 degrees')
    for s in (1, -1):
        p.cut('yz', tab(P.TAB['c']), *sorted((s * 31.0, s * 38.6)), name='Its room again, without ledge and rail')
        p.cut('yz', rect(3.0, S.BOARD_TOP, y0 + 1, S.BOARD_TOP + 5.5), *sorted((s * 31.0, s * P.IN_X)), name='No rail here, the front shell has it')
    S.side_screws(p, y=S.SIDE_Y[1:], strip=True)
    p.hole([(x, D.YR, z) for x, z in P.LUGS], '-y', 4.0, 8.0, name='M3 insert, motor plate')
    for s, y, z in P.DOOR_SCREWS:
        p.hole((s * P.FOOT_X, y, z), '-x' if s > 0 else '+x', 3.4, 7, head=6.6, name='M3 countersunk, door')
    p.hole([(x, yb, z) for x, z in P.SHOULDER], '+y', 3.4, 46.5, head=6.6, name='M3 countersunk, shoulder')
    t = P.TONGUE
    g = t['c']
    lip(p, y0 - t['y'] - g, y0 + 1, CUT, t['d'][0] - g, t['d'][1] + g, t['z'][0] - g)
    return p.done()


# ================================================================ door, guard
def rear_door():
    p = Part('Rear Door')
    yb, yi = P.YB, P.YB + P.DOOR_T
    e = p.tool('Outside shape')
    envelope(e, yb, yb + 14, yb, -1)
    p.ext('xz', rounded(P.door()), yb, yi, NEW, name='Plate')
    p.combine(e, COMMON, 'Soft outside edge of the body')
    p.chamfer(p.edges(lambda e, b: abs(b[1] - yb) < .01 and abs(b[4] - yb) < .01 and b[5] > 1), P.SEAM, 'Small chamfer all round')
    p.cut('xz', [circle(s * D.A[0], D.A[1], P.BRG_R + .3) for s in (1, -1)], P.CB - P.BRG_D - .55, yi + 1, name='Room for the inner bearings and the ends of their pins')
    t = P.HOOK
    g, z0, z1 = P.HOOK_GAP, 85.9, t['z']                               # the lower inside corner is cut away: there the door swings past the rear edge of the motor
    c = p.tool('Root of the tongue')
    c.ext('xz', rounded(P.door()), yi - .1, yi + g + .1, NEW, name='Root')
    c.cut('xz', [box(-60, -40, 60, z0), box(-60, z0 - 1, -t['x'], 99), box(t['x'], z0 - 1, 60, 99)], yi - 1, yi + 9, name='Only as wide as the tongue')
    p.combine(c, JOIN, 'Root of the tongue')
    c = p.tool('Tongue')
    c.ext('yz', [('M', (yi + g, z0)), ('L', (yi + .4, z0)), ('L', (yi + 1.7, z0 + 1.3)), ('L', (yi + 1.7, z1 - 1.05)), ('L', (yi + .65, z1)), ('L', (yi + g, z1)), ('L', (yi + g, z0))], -t['x'], t['x'], NEW, name='Tongue, hooks behind the back shell')
    c.ext('xz', rounded(P.door(1.45)), yi - 1, yi + 3, COMMON, name='Reaches 1.45 over the plate, prints free in the air')
    p.combine(c, JOIN, 'Tongue')
    for s, y, z in P.DOOR_SCREWS:
        x0, x1 = P.LUG_X
        c = p.tool('Lug')
        c.ext('xz', rounded([(s * x0, z - 4.0, .6), (s * x1, z - 4.0, .6), (s * x1, z + 3.6, .6), (s * x0, z + 3.6, .6)]), yi - .3, y + 3.6, NEW, name='Lug')
        p.combine(c, JOIN, 'Lug of the door')
        p.hole((s * x1, y, z), '-x' if s > 0 else '+x', 4.1, x1 - x0 - .8, name='M3 insert, door')
    S.board_stop(p, P.BOARD_Y, yi)
    p.word('LINK', (0, yb, P.MZ), '-y', P.NAME_H)
    return p.done()


def rim_guard():
    p = Part('Rim Guard')
    r0, r1 = P.GUARD_R
    a = P.GUARD_A
    y0, ym, y1 = P.GUARD_Y
    lo, hi = arc(r0, 90 - a, 90 + a, (0, P.MZ)), arc(r1, 90 + a, 90 - a, (0, P.MZ))
    p.ext('xz', [('M', lo[0]), ('A', lo[1], lo[2]), ('L', hi[0]), ('A', hi[1], hi[2]), ('L', lo[0])], y0, ym, NEW, name='Arch over the cam')
    x = P.crown_edge(P.TOP_Z) - .3
    p.ext('xz', rounded([(-x, 103.2), (x, 103.2), (x, P.TOP_Z - 1.2, .6), (-x, P.TOP_Z - 1.2, .6)]), y0, y1, JOIN, name='Flat top, flush with the crown')
    p.cut('xz', circle(0, P.MZ, r0), y0 - 1, y1 + 1, name='Clear of the cam')
    return p.done()
