"""Everything that OLGA Rail and OLGA Link have in common: numbers of the foot, helpers for the scripts of the two bodies, and the table of the shared parts.
Designed, not built. Text version: OLGA_SHARED.md. The part scripts are in olga_shared_parts.py, the camera bracket in olga_camera.py.

    import olga_shared as S
    # in a part script of the body, AFTER the outside shape and the hollow are made:
    S.foot_pocket(p, board_y, y=(y0, y1))        room for the robot plate, ledges that rest on it
    S.board_seat(p, board_y, y=(y0, y1))         rails for the board
    S.board_stop(door, board_y, y_in)            ribs on the rear door that keep the board in
    S.side_screws(p)                             four countersunk holes, x = +/-40
    S.usb_window(p, board_y)                     window, step and anchor hole of the flap, x = +40
    S.cable_exit(p, cable, y_out)                hole for grommet and cable, post for the cable ties
    # in the table:
    PARTS, CH, FITS = S.shared(board_y, cable=(x, z), gripper='link', y_out=-36)

y = (y0, y1) is the range of y that belongs to THIS printed part: inside faces of its walls plus about 0.5 of overlap, or the parting line. A body that is
split into a front and a back half calls foot_pocket and board_seat for both halves, each with its own range.
Two ways for the board, choose with out= in foot_pocket, board_seat and shared:
    'rear'  (OLGA Link) it slides in from the rear (-Y): ledges under both 50 mm edges, short rails above the four corners, a bar in front as stop.
            A door in the rear wall closes the opening (at least 71 wide, z 11.4 to 27). board_stop(door, ...) puts two ribs on the inside of that door,
            they hold the board. No screws in the board, the gripper may stay on the robot
    'down'  (OLGA Rail) it comes out through the foot, after the gripper is off the robot plate. Four M2 screws from below. board_y within +/-3.7,
            only the strips in front of and behind the board rest on the plate
All positions are in the world frame: flange face z = 0, +Z to the fingertips, +Y front.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for _d in (HERE, os.path.join(os.path.dirname(HERE), 'cadkit')):
    if _d not in sys.path:
        sys.path.append(_d)
import gdt_shared as G                                                    # noqa: E402
from frames import I, XM, XP, YM, YP, ZM, ZP, at, frame, mul               # noqa: E402
from shapes2d import circle, hull, rect, rounded                        # noqa: E402

# ---------------------------------------------------------------- the foot
PLATE = dict(x=35.2, y=29.0, t=8.0, r=6.5)       # half sizes, thickness, corner radius of the robot plate (6061)
PLAY = 0.2                                       # skirt to plate, every side
FOOT_X = 40.0                                    # outside of the two narrow sides, flat from z = FOOT_Z0 to FOOT_Z1 over |y| <= FOOT_Y
FOOT_Z0, FOOT_Z1, FOOT_Y = 0.4, 28.0, 24.0
LEDGE_Z = 8.0                                    # the body rests here on the plate
M6 = [(a * 17.678, b * 17.678) for a in (1, -1) for b in (1, -1)]
M6_SEAT = 3.7                                    # z of the bearing face of the M6 low heads. M6 x 10 then goes 6.3 into the robot, UR allows 8 (M6 x 12 would be 8.3: too long)
UR_M8 = [(40 * math.cos(math.radians(q)), 40 * math.sin(math.radians(q))) for q in (30, 90, 150, 210, 270, 330)]
UR_SEAT, UR_T = 5.6, 12.0                        # M8 x 12 goes 6.4 into the UR20 / UR30 flange, UR allows 7. Heads end at 10.6
DOWEL_X = 25.0
SIDE_Y = (12.0, -12.0)                            # M4 x 10 countersunk, two in each narrow side
SIDE_SCREW = 'm4x10_csk'      # 5.3 mm of thread in the robot plate (6061), 1.3 x diameter
SIDE_Z = 5.0                                     # height of the threads in the plate
SIDE_UP = 0.1                                    # the holes in the body sit this much higher, so the screws pull the body down
SIDE_D, SIDE_HEAD = 4.3, 8.8                      # close hole: the shank must help to carry (OLGA_SHARED.md, strength). Run a 4.3 drill through after printing
SCREW_SINK = 0.1                                 # flat of the head below the side face
STRIP = dict(l=23.8, h=9.4, t=3.0, gap=.2, glue=.15)      # Foot Strip, 3 mm aluminium glued flush into the foot round each side screw: length, height, thickness, play round it, room for the glue behind it

# ---------------------------------------------------------------- the board
BOARD = dict(x=35.0, y=25.0, t=1.6, r=1.5)       # half sizes
BOARD_TOP = 13.2                                 # z of the upper face
BOARD_H = 12.5                                   # parts and plugged-in connectors above the upper face
SOLDER = 3.0                                     # legs below the lower face, most: 0.6 air to the metal plate
BOARD_HOLES = [(a * 33.0, b * 23.2) for a in (1, -1) for b in (1, -1)]
USB_V, USB_H = 0.0, 1.7                          # middle of the USB-C socket: along y from the middle of the board, and above the upper face
USB_SIDE = 1                                     # 1: window in the right wall (+X), -1: left wall
try:
    import olga_board_dims as BD                 # sizes of the board
    USB_V, USB_H = getattr(BD, 'USB_V', USB_V), getattr(BD, 'USB_H', USB_H)
    BOARD_HOLES = list(getattr(BD, 'HOLES', BOARD_HOLES))
    BOARD_H = getattr(BD, 'HEIGHT', BOARD_H)
    USB_SIDE = getattr(BD, 'USB_SIDE', USB_SIDE)
except ImportError:
    BD = None
LEDGE_TOP = BOARD_TOP - BOARD['t'] - 0.2           # 11.4
BOARD_ROOM = (35.4, 25.3)                        # half size of the room around the board
LEDGE_X, RAIL_X, RAIL_V = 32.4, 33.0, (16.5, 25.3)   # inside edge of the ledges and of the rails above the board, rails from 16.5 to 25.3 off the middle of the board

# ---------------------------------------------------------------- USB window, right side
USB_WIN = (13.0, 7.8, 2.0)                       # y, z, corner radius: takes plugs up to 12.5 x 7.3
FLAP = dict(edge=1.3, t=1.5, anchor=15.5, c=0.12)    # step around the window, depth of the step, window middle to anchor hole, gap all round


def usb_z():
    return BOARD_TOP + USB_H


# ---------------------------------------------------------------- robot cable
CABLE_D = 5.3
GROM = dict(bore=5.1, neck=9.0, out=12.0, head=1.2, lip=10.6, lip_t=1.4)      # TPU grommet, outside flush
POST = dict(w=8.0, under=5.5, l=22.0, tie=(3.2, 1.6), ties=(6.0, 15.0))      # saddle under the cable: width, plastic below the cable, length, tunnel for the tie, distance of the two ties from the wall
CABLE_LINK = (-36.0, 26.0)                       # x, z, only a proposal

# ================================================================ helpers for the scripts of the bodies
XW = 38.5                                        # ledges and rails reach out to here, inside the material of the side walls


def _inside(y, x=XW, r=4.5):
    """plan of the material that belongs to a helper: corners cut round at the outside walls, so that nothing shows through the soft edges of the body"""
    a, b = [r if abs(q) > 30 else 0 for q in y]
    return rounded([(-x, y[0], a), (x, y[0], a), (x, y[1], b), (-x, y[1], b)])


def _clip(a, b, y, least=0.4):
    a, b = max(a, y[0]), min(b, y[1])
    return (a, b) if b - a > least else None


def foot_pocket(p, board_y=0.0, y=(-33.5, 33.5), front_top=12.9, out='rear'):
    """room for the robot plate (0.2 play all round) and the ledges that rest on it at z = 8.0. First adds the ledges, then cuts the plate.
    The skirt itself is the outside shape of the body, it must reach down to z = FOOT_Z0 and be solid from the pocket to the outside.
    front_top = height of the bar in front of the board, its stop"""
    px, py, by, r = PLATE['x'] + PLAY, PLATE['y'] + PLAY, BOARD_ROOM[1], PLATE['r']
    if out == 'down' and abs(board_y) > py - by:
        raise ValueError('board_y must stay within +/-%.1f when the board comes out through the foot' % (py - by))
    c = p.tool('Ledges on the robot plate')
    if out == 'rear':
        for s, n in ((1, 'right'), (-1, 'left')):
            c.ext('xy', rect(min(s * LEDGE_X, s * XW), y[0], max(s * LEDGE_X, s * XW), y[1]), LEDGE_Z - 1.0, LEDGE_TOP, name='Ledge, ' + n)
    q = _clip(board_y + by, y[1], y, 1.6)          # thinner than 1.6 is no bar, only a skin: put the parting line at or behind board_y + 25.3
    if q:
        c.ext('xy', rect(-XW, q[0], XW, q[1]), LEDGE_Z - 1.0, front_top, name='Ledge, front, stop of the board')
    q = _clip(y[0], board_y - by, y, 1.6)
    if q and out == 'down':
        c.ext('xy', rect(-XW, q[0], XW, q[1]), LEDGE_Z - 1.0, LEDGE_TOP, name='Ledge, rear')
    c.ext('xy', _inside(y), 0, 30, 'common', name='Stay inside the soft edges')
    p.combine(c, 'join')
    p.cut('xy', rounded([(-px, -py, r), (px, -py, r), (px, py, r), (-px, py, r)]), -1.0, LEDGE_Z, name='Room for the robot plate')
    q = _clip(board_y - by, board_y + by, (y[0] - 9, y[1] + 9))
    if q and out == 'down':
        p.cut('xy', rect(-BOARD_ROOM[0], q[0], BOARD_ROOM[0], q[1], 1.0), -1.0, BOARD_TOP + 0.3, name='Way out for the board')


def board_seat(p, board_y=0.0, y=(-33.5, 33.5), x_wall=XW, high=5.0, out='rear'):
    """out='down': four posts that grow out of the side walls (45 degrees on both flanks), for M2 x 6 thread forming screws from below.
    out='rear': rails above the four corners of the board (they reach 2 mm over it, 45 degrees at both ends, print with +Y or -Y up) and four thin crush ribs below,
    0.1 too high on purpose, so that the board does not rattle. x_wall: the rails reach out to here, it must lie inside the material of the wall.
    The ledges come from foot_pocket."""
    if out == 'down':
        return _posts(p, board_y, y, x_wall, max(high, 8.0))
    a, b = RAIL_V
    for s, m in ((1, 'right'), (-1, 'left')):
        for t, n in ((1, 'front'), (-1, 'rear')):
            v0, v1 = sorted((board_y + t * a, board_y + t * (b + .5)))
            q = _clip(v0 - 3.0, v1 + 3.0, y)
            if not q or q[1] - q[0] < 4.0:
                continue
            d = x_wall - RAIL_X
            loop = [(s * RAIL_X, v0), (s * RAIL_X, v1), (s * x_wall, v1 + d), (s * x_wall, v0 - d)]
            c = p.tool(f'Rail over the board, {m} {n}')
            c.ext('xy', rounded(loop if s < 0 else loop[::-1]), BOARD_TOP + 0.1, BOARD_TOP + high, 'new', name='Rail')
            c.ext('xy', _inside(y, x_wall), BOARD_TOP - 1, BOARD_TOP + high + 1, 'common', name='Only this side of the parting line')
            p.combine(c, 'join')
            w = _clip(v0 + 1.5, v1 - 2.0, y)
            if w and w[1] - w[0] > 2:
                p.ext('xy', rect(min(s * 34.0, s * 34.7), w[0], max(s * 34.0, s * 34.7), w[1]), LEDGE_TOP - .3, BOARD_TOP - BOARD['t'] + 0.1, name=f'Crush rib, {m} {n}')


def _posts(p, board_y, y, x_wall, high):
    for n, (u, v) in enumerate(BOARD_HOLES, 1):
        yy = board_y + v
        if not y[0] < yy < y[1]:
            continue
        if yy - y[0] < 2.6 or y[1] - yy < 2.6:
            raise ValueError('the parting line or wall at y = %s comes too close to the board screw at y = %.1f (2.6 needed)' % (y, yy))
        s = 1 if u > 0 else -1
        c = p.tool(f'Board post {n}')
        c.ext('xy', hull([(u, yy, 2.4), (s * x_wall, yy - 7.4, 0), (s * x_wall, yy + 7.4, 0)]), BOARD_TOP, BOARD_TOP + high, 'new', name='Post')
        c.ext('xy', _inside(y, x_wall), BOARD_TOP - 1, BOARD_TOP + high + 1, 'common', name='Only this side of the parting line')
        p.combine(c, 'join')
        p.hole((u, yy, BOARD_TOP), '+z', 1.7, 6.2, name=f'M2 thread forming, board {n}')


def board_stop(p, board_y=0.0, y_in=-33.4, y_from=None):
    """for the rear door: two upright ribs that end 0.1 behind the board. y_in = inside face of the door, y_from = where the rib starts inside the door"""
    y1, y0 = board_y - BOARD['y'] - 0.1, (y_in - 0.6 if y_from is None else y_from)
    if y1 - y_in < 0.3:
        raise ValueError('no room between door and board')
    p.ext('xy', [rect(s * 25.0 - 1.5, y0, s * 25.0 + 1.5, y1) for s in (1, -1)], LEDGE_TOP + 0.6, BOARD_TOP + 5.0, name='Ribs that hold the board')


def side_screws(p, sides=(1, -1), y=SIDE_Y, strip=False):
    """countersunk holes for the M4 x 10 that hold the body on the robot plate.
    strip: a pocket for the Foot Strip round every hole, open at the bottom and toward y = 0. The cone of the screw then sits in metal, the hole in the plastic is only the way of the screw"""
    if strip:
        k, z = STRIP, SIDE_Z + SIDE_UP
        for s in sides:
            for q in y:
                g = 1 if q > 0 else -1
                e = q + g * (k['l'] / 2 + k['gap'])
                p.cut('yz', rect(min(-g, e), -1, max(-g, e), z + k['h'] / 2 + k['gap']), *sorted((s * (FOOT_X - k['t'] - k['glue']), s * (FOOT_X + 1))), name='Pocket for the Foot Strip')
            p.hole([(s * FOOT_X, q, z) for q in y], '-x' if s > 0 else '+x', 4.8, 8.0, name='Way of the M4, ' + ('right' if s > 0 else 'left'))
        return
    for s in sides:
        p.hole([(s * FOOT_X, q, SIDE_Z + SIDE_UP) for q in y], '-x' if s > 0 else '+x', SIDE_D, 8.0, head=SIDE_HEAD, sink=SCREW_SINK, name='M4 countersunk, ' + ('right' if s > 0 else 'left'))


def _flap_dir(board_y):
    """the anchor of the flap lies on the side of the window that has more room"""
    return -1 if board_y + USB_V > 0.01 else 1


def flap_box(board_y=0.0, d=0.0):
    """y0, z0, y1, z1 of the step in the wall, moved in by d"""
    y, z, g, e = board_y + USB_V, usb_z(), _flap_dir(board_y), FLAP['edge'] - d
    a, b = y - g * (USB_WIN[0] / 2 + e), y + g * (FLAP['anchor'] + 3.4 - d)
    h = USB_WIN[1] / 2 + e
    return min(a, b), z - h, max(a, b), z + h


def flap_outline(board_y=0.0, d=0.0):
    """outline (y, z) of the step in the wall, moved in by d"""
    return rect(*flap_box(board_y, d), 3.4 - d)


def usb_window(p, board_y=0.0, pad=True):
    """window for the USB-C plug, step for the flap (flush with x = USB_SIDE * 40) and the hole of its anchor. pad: first makes the wall solid behind the flap (x 35.5 to 39)"""
    y, z, g = board_y + USB_V, usb_z(), _flap_dir(board_y)
    if pad:
        q = flap_outline(board_y, -1.2)
        p.ext('yz', q, *sorted((USB_SIDE * (BOARD_ROOM[0] + 0.1), USB_SIDE * (FOOT_X - 1.0))), name='Solid wall behind the flap')
    s = USB_SIDE
    span = lambda a, b: sorted((s * a, s * b))
    p.cut('yz', flap_outline(board_y), *span(FOOT_X - FLAP['t'], FOOT_X + 3), name='Step for the USB flap')
    p.cut('yz', rect(y - USB_WIN[0] / 2, z - USB_WIN[1] / 2, y + USB_WIN[0] / 2, z + USB_WIN[1] / 2, USB_WIN[2]), *span(BOARD_ROOM[0] - 3, FOOT_X), name='USB window')
    p.spin(rounded([(0, 0), (1.7, 0), (1.7, 1.6), (2.9, 2.2), (2.9, 8), (0, 8)]), (s * (FOOT_X - FLAP['t'] + .01), y + g * FLAP['anchor'], z), '-x' if s > 0 else '+x', 'cut',
           'Hole for the anchor of the flap')


def cable_exit(p, cable=CABLE_LINK, y_out=-36.0, wall=2.6, post=True, below=True):
    """rear wall: hole with counterbore for the grommet, and inside a saddle for two cable ties. y_out = outside face of the rear wall, wall = its thickness.
    below: the saddle lies under the cable (False: above it)"""
    x, z = cable
    s = -1 if below else 1
    if post:
        a, b = sorted((z + s * (CABLE_D / 2 + POST['under']), z + s * 1.1))
        p.ext('xz', rect(x - POST['w'] / 2, a, x + POST['w'] / 2, b, 1.0), y_out + wall - 0.6, y_out + wall + POST['l'], name='Saddle for the robot cable')
        p.cut('xz', circle(x, z, CABLE_D / 2), y_out + wall + 2.0, y_out + wall + POST['l'] + 1, name='Trough of the saddle')
        w, h = POST['tie']
        zt = z + s * (CABLE_D / 2 + 1.4)
        for i, q in enumerate(POST['ties']):
            yy = y_out + wall + q
            p.cut('yz', rect(yy - w / 2, min(zt, zt + s * h), yy + w / 2, max(zt, zt + s * h), .4), x - 9, x + 9, name=f'Tunnel for cable tie {i + 1}')
    p.cut('xz', circle(x, z, GROM['neck'] / 2), y_out - 1, y_out + wall + 1.9, name='Hole for the grommet')
    p.cut('xz', circle(x, z, GROM['out'] / 2 + .1), y_out - 1, y_out + GROM['head'], name='Counterbore, grommet flush')


# ================================================================ the table
def own(f, kind='printed', mat='petcf', bom='printed', **k):
    return dict(make='olga_shared_parts.' + f, kind=kind, mat=mat, bom=bom, **k)


def buy(f, mat='steel', bom='', **k):
    return dict(step=f + '.step', kind='bought', mat=mat, bom=bom or f, **k)


def shared(board_y=0.0, cable=CABLE_LINK, gripper='link', y_out=-36.0, wall=2.6, below=True, step=1, late=20, out='rear', camera=False):
    """(PARTS, CH, FITS) of all shared parts, everything in group 'body'.
    out = way of the board, 'down' adds its four M2 screws.  camera=True: the side screws are 4 mm longer and sit in the Camera Bracket (olga_camera.py)
    step = assembly step of the robot plate, late = step of board, cable, flap. The four side screws get late + 2"""
    side, away = ('m4x16_csk', 4.0) if camera else (SIDE_SCREW, 0.0)
    black, steel = (.12, .12, .13), (.62, .64, .67)
    PARTS = {
        'Robot Plate': own('robot_plate', 'machined', '6061', 'JLCCNC 6061, milled'), 'Centring Ring': own('centring_ring', up='z'),
        'USB Flap': own('usb_flap', mat='tpu', up='-x'), 'Cable Grommet': own('cable_grommet', mat='tpu', up='z', col=(.13, .14, .16)),
        'Board': dict(step='olga_board.step', kind='bought', mat='pcb', bom='OLGA board, electrical/olga_board', g=30),
        'olga_robot_cable': buy('olga_robot_cable', 'tpu', 'Same Sky CDM818-08A-01FRA-1M-67', g=8, col=(.10, .10, .11)),
        'olga_cable_tie': buy('olga_cable_tie', 'pom', 'DigiKey PLT1M-C0 (Panduit, 2.5 x 99)', g=.3, col=(.12, .12, .13)),
        'm6x10_low': buy('m6x10_low', bom='McMaster 93070A141', col=black), 'dowel_6x12': buy('dowel_6x12', bom='McMaster 98380A149 (single)', col=steel),
        side: buy(side, bom='McMaster 91294A194' if camera else 'McMaster 91294A190', col=black),
    }
    CH = []
    B = lambda n, f=I, s=step: CH.append(('body', n, f, s))
    B('Centring Ring')
    B('Robot Plate')
    B('dowel_6x12', at(DOWEL_X, 0, .75))                                 # 5.25 out on the side of the robot: its hole in the flange can be only 6 deep
    for x, y in M6:
        B('m6x10_low', frame((x, y, M6_SEAT), ZM))
    B('Board', at(0, board_y, BOARD_TOP), late)
    if out == 'down':
        PARTS['m2x6_plastic'] = buy('m2x6_plastic', 'stainless', 'McMaster 99461A915')
        for x, y in BOARD_HOLES:
            B('m2x6_plastic', frame((x, board_y + y, BOARD_TOP - BOARD['t']), ZP), late)
    B('olga_robot_cable', at(cable[0], y_out, cable[1]), late)
    B('Cable Grommet', frame((cable[0], y_out, cable[1]), YP, XP), late)
    for q in POST['ties']:
        B('olga_cable_tie', frame((cable[0], y_out + wall + q, cable[1]), YP, XP if below else XM), late)
    g = _flap_dir(board_y)
    y = board_y + USB_V
    s = float(USB_SIDE)
    B('USB Flap', ((s * FOOT_X, y, usb_z()), (s, 0., 0.), (0., float(g), 0.), (0., 0., s * g)), late + 1)
    for s in (1, -1):
        for q in SIDE_Y:
            B(side, frame((s * (FOOT_X - SCREW_SINK + away), q, SIDE_Z + SIDE_UP / 2), XM if s > 0 else XP), late + 2)
    FITS = [
        ('Robot Plate', 'dowel_6x12', 'dowel fit'), (side, 'Robot Plate', 'M4 thread in the plate'),
        ('m2x6_plastic', '*Shell', 'forms its thread'), ('m2x6_plastic', '*Body*', 'forms its thread'),
        ('Board', '*Shell', 'crush ribs, 0.1 too high, so that the board sits tight'), ('Board', '*Body*', 'crush ribs, 0.1 too high, so that the board sits tight'),
        ('USB Flap', '*Shell', 'soft plug'), ('USB Flap', '*Body*', 'soft plug'), ('Cable Grommet', '*Shell', 'soft lip'), ('Cable Grommet', '*Body*', 'soft lip'), ('Cable Grommet', 'olga_robot_cable', '0.1 tight on the cable'),
        ('olga_cable_tie', 'olga_robot_cable', 'pulled tight'), ('olga_robot_cable', '*Shell', 'cable pressed into its saddle'), ('olga_robot_cable', '*Body*', 'cable pressed into its saddle'), 
    ]
    return PARTS, CH, FITS


def foot_strips(front=1, rear=1):
    """(PARTS, CH, FITS) of the four Foot Strips. front, rear = assembly step of the strips at y > 0 and at y < 0"""
    P = {'Foot Strip': own('foot_strip', 'machined', '6061', 'JLCCNC sheet metal, aluminium 3.0, laser cut, countersunk, black, 4 pieces', col=(.17, .175, .19))}
    CH = [('body', 'Foot Strip', frame((s * (FOOT_X - STRIP['t']), q, SIDE_Z + SIDE_UP), XP if s > 0 else XM, YP), front if q > 0 else rear) for s in (1, -1) for q in SIDE_Y]
    return P, CH, [('m4x*_csk', 'Foot Strip', 'cone seat')]


# workshop drawings of the shared metal parts, for DRAW in table.py. One plate, one drawing: both grippers take this entry
DRAW = {                                                               # their GD&T: gdt_shared.py
    'Robot Plate': dict(material='Aluminium 6061-T6', finish='As machined, no coating', threads={3.3: 'M4'}, section='y=-17.68', tol={6.0: 'H7', 31.6: '+0.1/0', 11.0: '+0.2/0'},
                        notes=['Fits the robot flange ISO 9409-1-50-4-M6.', 'If you cannot hold 6 H7: drill 5.8 +0.05/0 at the same place and tell us, the buyer reams it.', 'No coating: the plate is the ground of the hand.'], gdt=G.GDT['Robot Plate']),
    'UR Adapter': dict(material='Aluminium 6061-T6', finish='As machined, no coating', threads={5.0: 'M6'}, tol={6.0: 'H7', 8.08: '+0.05/0', 50.1: '+0.1/0', 31.6: '+0.1/0', 9.0: '+0.2/0'},
                       notes=['Fits the robot flange ISO 9409-1-80-6-M8 on the back and the Robot Plate of OLGA on the front.', 'The six M8 heads must sit fully below the front face.', 'If you cannot hold 6 H7: drill 5.8 +0.05/0 at the same place and tell us, the buyer reams it.'], gdt=G.GDT['UR Adapter']),
    'Foot Strip': dict(material='Aluminium 5052-H32 or 6061-T6, 3.0 sheet', finish='Anodised black, or as cut', notes=['Four equal pieces. Laser cut, countersink M4 90 deg, 8.8 +/-0.3, from one side, may be made by hand after cutting.', 'Can also be sawn from a flat bar 10 x 3 and filed to 9.4 x 23.8.'], gdt=G.GDT['Foot Strip']),
}


def ur_adapter(step=1):
    """(PARTS, CH, FITS) between a UR20 or UR30 and the robot plate. Same world frame, so the robot flange is then at z = -12"""
    black, steel = (.12, .12, .13), (.62, .64, .67)
    P = {'UR Adapter': own('ur_adapter', 'machined', '6061', 'JLCCNC 6061, milled'), 'Centring Ring 80': own('centring_ring_80', up='z'),
         'm8x12_low': buy('m8x12_low', bom='McMaster 93070A170', col=black), 'dowel_8x16': buy('dowel_8x16', bom='McMaster 91595A552 (8 m6 x 16, alloy steel)', col=steel)}
    F = at(0, 0, -UR_T)
    CH = [('body', 'UR Adapter', F, step), ('body', 'Centring Ring 80', F, step), ('body', 'dowel_8x16', at(40, 0, -UR_T), step)]
    CH += [('body', 'm8x12_low', frame((x, y, UR_SEAT - UR_T), ZM), step) for x, y in UR_M8]
    return P, CH, [('m6x10_low', 'UR Adapter', 'thread M6'), ('dowel_6x12', 'UR Adapter', 'dowel fit')]
