"""The two printed housings of OLGA Iris and its rubber stop. World frame, heights as in the finished hand.

    Body        PET-CF, its flat top (z = 78.0) on the bed: foot, board, cable, three pockets for springs and lower bearings. The motor unit goes in from below
    Crown       PET-CF, its flat top (z = 100.7) on the bed: three upper bearings, the stops, the name
    Stop Pad    TPU 95A, three equal ones, pushed into the crown from below
No supports: every ledge inside has a 45 degree roof."""
import math

from fx import *
import olga_shared as S
import params as D
import params_body as P

_polar = lambda r, a: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))


def _at(k, loop):
    """outline drawn at a pivot, x = outward -> world"""
    return move(loop, *_polar(D.R, D.PIVOTS[k]), rot=D.PIVOTS[k])


def _pivots(r):
    return [circle(*_polar(D.R, a), r) for a in D.PIVOTS]


def _leg(wall, back=0.0):
    """slot for the lower leg of a spring (wall = 0), or the block round it"""
    a, b = D.leg_low()
    w = D.LEG_W / 2 + wall
    return move(rect(-w, -back, w, P.LEG['reach'] + wall, 1.0), *a, rot=b - 90)


# ================================================================ body
def _foot(q):
    """ledges on the robot plate, thicker walls behind the metal strips, posts for the board"""
    zl, zt, by, x = S.LEDGE_Z - 1.0, S.LEDGE_TOP, S.BOARD_ROOM[1], P.IN
    for s, n in ((1, 'front'), (-1, 'rear')):
        q.ext('yz', rounded([(s * by, zl), (s * 44, zl), (s * 44, zt + 44 - by), (s * by, zt)]), -x, x, JOIN, name=f'Ledge, {n}, 45 degree roof')
    xs, zs = P.STRIP_WALL
    for s, n in ((1, 'right'), (-1, 'left')):
        q.ext('xz', rounded([(s * xs, zl), (s * x, zl), (s * x, zs + x - xs), (s * xs, zs)]), -by - .5, by + .5, JOIN, name=f'Thicker wall behind the metal strips, {n}')
    y0, _, y1, z = S.flap_box(P.BOARD_Y, -1.2)
    a, b = S.BOARD_ROOM[0] + .1, S.FOOT_X - 1.0
    q.ext('xz', rounded([(a, z - 5), (b, z - 5), (b, z + b - a), (a, z)]), y0, y1, JOIN, name='45 degree slope on the solid wall behind the USB flap, this side looks to the bed')
    k = P.POST
    for n, (u, v) in enumerate(S.BOARD_HOLES, 1):
        s = 1 if u > 0 else -1
        z0, z1 = S.BOARD_TOP, S.BOARD_TOP + k['h']
        q.ext('xz', rounded([(s * k['x'], z0), (s * x, z0), (s * x, z1 + x - k['x']), (s * k['x'], z1)]), P.BOARD_Y + v - k['y'], P.BOARD_Y + v + k['y'], JOIN, name=f'Board post {n}')


def _foot_cuts(p):
    px, py, r = S.PLATE['x'] + S.PLAY, S.PLATE['y'] + S.PLAY, S.PLATE['r']
    p.cut('xy', rounded([(-px, -py, r), (px, -py, r), (px, py, r), (-px, py, r)]), -1.0, S.LEDGE_Z, name='Room for the robot plate')
    bx, by = S.BOARD_ROOM
    p.cut('xy', rect(-bx, P.BOARD_Y - by, bx, P.BOARD_Y + by, 1.0), -1.0, S.BOARD_TOP, name='Way out for the board')
    p.hole([(u, P.BOARD_Y + v, S.BOARD_TOP) for u, v in S.BOARD_HOLES], '+z', 1.7, 6.2, name='M2 thread forming, board')
    S.side_screws(p, strip=True)
    S.usb_window(p, P.BOARD_Y)
    y, z = P.BOARD_Y + S.USB_V, S.usb_z()
    lo = move(S.flap_outline(P.BOARD_Y), 0, -.25)
    p.cut('yz', lo, S.FOOT_X - S.FLAP['t'], S.FOOT_X + 3, name='A little more air under the flap, this edge prints over air')


def _cable(p):
    (x, z), y0 = P.CABLE, -P.FOOT_Y
    r, (w, h) = S.CABLE_D / 2, S.POST['tie']
    p.cut('xz', circle(x, z, r), y0 + 4.6, y0 + 24, name='Trough of the saddle')
    zt = z + r + 1.4
    p.cut('yz', [rect(y0 + 2.6 + q - w / 2, zt, y0 + 2.6 + q + w / 2, zt + h, .4) for q in S.POST['ties']], x - 9, x + 9, name='Tunnels for the cable ties')
    S.cable_exit(p, P.CABLE, y_out=y0, post=False)
    p.cut('xz', circle(x, z, S.GROM['out'] / 2), y0 + 2.6, y0 + 4.7, name='Room for the lip of the grommet')


def _inside(q, name, d, z0, z1=P.SEAM):
    """helper solid: the outside shape, moved in by d"""
    c = q.tool(name)
    c.ext('xy', P.foot(d), z0, P.KNEE, NEW, name=name + ', foot')
    c.loft(P.shell(d, z1), JOIN, name)
    return c


def body():
    p = Part('Body')
    p.ext('xy', P.foot(), P.FOOT_Z, P.KNEE, NEW, name='Foot')
    p.loft(P.shell(), JOIN, 'From the foot to the rounded triangle')
    zp, zs = P.ROOM[1], P.SEAM
    p.combine(_inside(p, 'Inside', P.SKIN, P.ROOM[0], zp), CUT, 'Hollow')
    top = zp + .5
    q = p.tool('Everything inside')
    q.ext('xy', _pivots(P.TUBE_R), P.TUBE_Z, top, NEW, name='Three pockets')
    q.ext('xy', [_at(k, _leg(P.LEG['wall'])) for k in range(3)], P.LEG['z'], top, JOIN, name='Blocks for the lower legs of the springs')
    g = P.RIB
    for a in g['a']:
        q.ext('xy', move(rect(g['r'], -g['t'] / 2, 90, g['t'] / 2), rot=a), g['z'], top, JOIN, name=f'Rib {a:.0f}')
    q.ext('xy', [circle(*_polar(P.SCREW_R, a), P.SCREW_BOSS[0]) for a in P.SCREW_A], P.SCREW_BOSS[1], top, JOIN, name='Bosses for the crown')
    (x, z), w = P.CABLE, P.SADDLE['w'] / 2
    q.ext('xy', rect(x - w, -P.FOOT_Y, x + w, -P.FOOT_Y + 2.6 + P.SADDLE['l'], 1.0), z + 1.1, top, JOIN, name='Saddle for the robot cable')
    _foot(q)
    q.combine(_inside(q, 'Inside the skin', 1.0, P.FOOT_Z), COMMON, 'Stay inside the skin')
    p.combine(q, JOIN, 'Everything inside')
    p.chamfer(p.rim('z', zs), P.SEAM_C, 'Edge at the seam')
    # everything that is cut out between the foot and the seam, collected in one helper solid
    c = p.tool('Motor, pockets and screws')
    c.ext('xy', D.motor_plate_outline(P.MOTOR_WAY), -1.0, zp, NEW, name='Way in for the motor unit, seat of the Motor Plate')
    c.ext('xy', circle(0, 0, D.MOTOR_ROOM), D.M_REAR - .6, zp, JOIN, name='Air round the motor')
    x0, x1, y1, z1 = P.PLUG_WAY
    c.ext('xy', rect(x0, 15, x1, y1, 3.0), -1.0, z1, JOIN, name='Way in for the motor plug')
    x0, x1, y1, z1 = P.PLUG_GROOVE
    c.ext('xy', rect(x0, P.PLUG_WAY[2] - 4, x1, y1, .8), -1.0, z1, JOIN, name='Groove for the corner of the motor plug')
    c.ext('xy', circle(0, 0, P.PINION_ROOM), zp - 1, zs + 1, JOIN, name='Way in for hub and pinion')
    c.ext('xy', [circle(*_polar(D.RING_R, a), 3.1) for a in D.RING_A], zp - 1, zp + .6, JOIN, name='Room for the screw heads of the motor')
    c.ext('xy', [circle(*_polar(r, a), 2.0) for r, a in D.MP_EARS], zp - 1, zs + 1, JOIN, name='M3 inserts from below, Motor Plate')
    c.ext('xy', _pivots(D.SPR_ROOM), D.LOW_BRG[1], zs + 1, JOIN, name='Room for the springs')
    c.ext('xy', _pivots(P.LOW_SEAT), D.LEDGE, D.LOW_BRG[1] + .1, JOIN, name='Seats of the lower bearings')
    h = P.LEDGE_FLAT - P.LEDGE_R
    for k, al in enumerate(D.PIVOTS, 1):
        c.turn(rounded([(0, P.HEAD_ROOM), (P.LEDGE_R - 1.2, P.HEAD_ROOM), (P.LEDGE_R, P.HEAD_ROOM + 1.2), (P.LEDGE_R, D.LEDGE - h), (P.LEDGE_FLAT, D.LEDGE), (P.LEDGE_FLAT, D.LEDGE + .1), (0, D.LEDGE + .1)]), JOIN, at=_polar(D.R, al), name=f'Ledge and way for the lower end of the sector {k}')
    c.ext('xy', [_at(k, _leg(0, 2.0)) for k in range(3)], D.LOW_BRG[1], zs + 1, JOIN, name='Slots for the lower legs')
    c.ext('xy', [circle(*u, D.ZERO['d'] / 2) for u in D.zero_holes()], zp - 1, zs + 1, JOIN, name='Holes for the pins that hold the wound springs')
    (r, h), zi, zl = P.SPIGOT, P.INSERT_Z, P.INSERT_L
    r += P.SPIGOT_PLAY
    for a in P.SCREW_A:
        c.turn(rounded([(0, zi - zl - 2.3), (2.3, zi - zl - 2.3), (2.3, zi - zl - .6), (2.8, zi - zl - .6), (2.8, zi), (r, zs - h), (r, zs + 1), (0, zs + 1)]), JOIN, at=_polar(P.SCREW_R, a), name=f'Seat for the nose of the crown and M4 insert {a:.0f}')
    p.combine(c, CUT, 'Motor, pockets and screws')
    _foot_cuts(p)
    _cable(p)
    return p.done()


# ================================================================ crown
def _stop(k, a, y0, y1):
    """upright wall for a stop: a = direction of its face seen from the pivot k, y0 and y1 = from and to, square to this direction"""
    return _at(k, move(rect(P.STOP_R, y0, 45, y1), rot=a))


def pad_outline(d=0.0):
    """T of the rubber stop, x = away from the pivot, y = into the wall. d = play"""
    g = P.PAD
    (x0, x1), t, (w, l), (wf, f) = g['r'], g['t'], g['stem'], g['foot']
    m, w, wf = (x0 + x1) / 2, w / 2 + d, wf / 2 + d
    e = t + l
    if d:                                                              # only the T, the slot in the crown
        return rounded([(m - w, t - 1), (m + w, t - 1), (m + w, e - d), (m + wf, e - d), (m + wf, e + f + d), (m - wf, e + f + d), (m - wf, e - d), (m - w, e - d)])
    return rounded([(x0, 0, 1.0), (x1, 0, 1.0), (x1, t, .6), (m + w, t), (m + w, e), (m + wf, e, .4), (m + wf, e + f, .4), (m - wf, e + f, .4), (m - wf, e, .4), (m - w, e), (m - w, t), (x0, t, .6)])


def crown():
    p = Part('Crown')
    z0, z1, zi, c = P.SEAM, P.TOP, P.TOP - P.CROWN_T, P.EDGE_C
    p.ext('xy', P.head(), z0, z1, NEW, name='Outside')
    p.chamfer(p.rim('z', z1), c, 'Upper edge, 45 degrees off the bed')
    p.fillet(p.edges(lambda e, b: abs(b[2] - z1 + c) < 1e-3 and abs(b[5] - z1 + c) < 1e-3), P.EDGE_R, 'Upper edge, big round')
    p.fillet(p.rim('z', z1), P.EDGE_r, 'Upper edge, small round', must=False)
    p.chamfer(p.rim('z', z0), P.SEAM_C, 'Edge at the seam')
    h = p.tool('Inside')
    h.ext('xy', P.head(P.WALL), z0 - 1, zi, NEW, name='Inside')
    h.chamfer(h.rim('z', zi), 3.6, 'Follows the soft edge')
    p.combine(h, CUT, 'Hollow')
    q = p.tool('Everything inside')
    q.ext('xy', _pivots(P.HOUSING_R), D.SEC_Z[1], zi + .5, NEW, name='Houses of the upper bearings')
    t = P.RIBS['t'] / 2
    for k in range(3):
        q.ext('xy', _at(k, move(rect(0, -t, D.R * math.sqrt(3), t), rot=150)), P.RIBS['z'], zi + .5, JOIN, name=f'Rib from house to house {k + 1}')
        for a in (-75, 0, 75):
            q.ext('xy', _at(k, move(rect(P.TOP_SEAT + 1, -t, 50, t), rot=a)), P.RIBS['z'], zi + .5, JOIN, name=f'Rib to the wall {k + 1} {a}')
        q.ext('xy', _stop(k, P.STOP_A, P.PAD['t'], P.STOP_T + P.PAD['t']), P.STOP_Z, zi + .5, JOIN, name=f'Stop open {k + 1}')
        q.ext('xy', _stop(k, P.REST_A, -P.REST_T, 0), P.STOP_Z, zi + .5, JOIN, name=f'Stop closed {k + 1}')
    cs = [_polar(P.SCREW_R, a) for a in P.SCREW_A]
    q.ext('xy', [circle(*u, P.COL_R) for u in cs], z0, zi + .5, JOIN, name='Columns of the screws')
    q.ext('xy', [move(rect(P.SCREW_R, -t, 75, t), rot=a) for a in P.SCREW_A], z0, zi + .5, JOIN, name='Webs to the wall')
    R, w = P.COL_ROOT, t + P.WEB_ROOT
    r = P.SCREW_R + math.sqrt(P.COL_R ** 2 - w ** 2)
    q.ext('xy', [move(rounded([(P.SCREW_R, -w), (r, -w), (r + P.WEB_ROOT, -t), (r + P.WEB_ROOT, t), (r, w), (P.SCREW_R, w)]), rot=a) for a in P.SCREW_A], z0, zi + .5, JOIN, name='Webs, wider where they leave the column')
    arc = [(P.COL_R + R - R * math.cos(math.radians(a)), zi - R + R * math.sin(math.radians(a))) for a in range(0, 91, 15)]
    for i, u in enumerate(cs, 1):
        q.turn(rounded([(0, zi - R), *arc, (P.COL_R + R, zi + .5), (0, zi + .5)]), JOIN, at=u, name=f'Column {i}, round root under the flat top')
    h = q.tool('Inside the skin')
    h.ext('xy', P.head(1.2), z0, z1 - 1.2, NEW, name='Inside the skin')
    h.chamfer(h.rim('z', z1 - 1.2), 4.6, 'Stays inside the soft edge')
    q.combine(h, COMMON, 'Stay inside the skin')
    r, l = P.SPIGOT
    for i, u in enumerate(cs, 1):
        q.turn(rounded([(0, z0 - l), (r - .4, z0 - l), (r, z0 - l + .4), (r, z0 + .5), (0, z0 + .5)]), JOIN, at=u, name=f'Nose {i}, centres the crown')
    p.combine(q, JOIN, 'Everything inside')
    # bearings
    p.cut('xy', _pivots(P.TOP_SEAT), D.SEC_Z[1] - 1, D.TOP_BRG[1], name='Seats of the upper bearings')
    p.cut('xy', _pivots(P.LIP_R), D.TOP_BRG[1] - 1, z1 + 1, name='Openings for the arms')
    p.chamfer(p.edges(lambda e, b: abs(b[2] - D.SEC_Z[1]) < 1e-3 and abs(b[5] - D.SEC_Z[1]) < 1e-3 and 36.5 < b[3] - b[0] < 37.5), .5, 'Way in for the bearings', must=False)
    p.chamfer(p.edges(lambda e, b: abs(b[2] - z1) < 1e-3 and abs(b[5] - z1) < 1e-3 and 32 < b[3] - b[0] < 33.5), .6, 'Edge of the openings', must=False)
    p.hole([(*u, z1) for u in cs], '-z', 4.5, 40, head=8.8, name='M4 countersunk, crown')
    p.cut('xy', [_at(k, move(pad_outline(P.PAD['play']), rot=P.STOP_A)) for k in range(3)], P.STOP_Z - 1, P.PAD['z'][1] + .1, name='Slots for the rubber stops')
    if P.WORD['h']:                                                    # strength calculation: no letters
        for text, a in (('OLGA', 150.0), ('IRIS', 30.0)):
            p.word(text, (*_polar(P.WORD['r'], a), P.WORD['z']), ('wall', a), P.WORD['h'])
    return p.done()


def stop_pad():
    """Stop Pad, rubber. Frame: pivot = Z axis, x = along the face of the stop"""
    p = Part('Stop Pad')
    p.ext('xy', pad_outline(), *P.PAD['z'], NEW, name='Pad')
    return p.done()


ALL = (body, crown, stop_pad)
if __name__ == '__main__':
    for f in ALL:
        f()
