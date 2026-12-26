"""Printed body of OLGA Rail, owner RAIL BODY. World frame, closed hand. Designed, not built.

    Front Shell   PET-CF, y = +35.75 on the bed. Holds the rail of the right jaw. Plain outside, only OLGA
    Back Shell    PET-CF, y = -35.75 on the bed. The same shell turned half a turn about Z. Holds the rail of the left jaw, the cable exit and the heads of the four long screws
Both are drawn by one function, _shell(). It is written in the frame of the front shell, class Turned turns every feature for the back shell.
No supports: outside edges start at 45 degrees, all rooms are open to the parting line."""
import math

from fx import *
import olga_shared as S
import params as D
import params_body as P

_FLIP = {'+x': '-x', '-x': '+x', '+y': '-y', '-y': '+y', '+z': '+z', '-z': '-z'}


class Turned:
    """a Part that is drawn in the frame of the front shell. back=True: every feature is turned half a turn about Z"""

    def __init__(self, p, back):
        self.p, self.b = p, back

    def lp(self, axis, loops):
        if not self.b:
            return loops
        f = (lambda q: move(q, rot=180)) if axis == 'xy' else (lambda q: move(q, mir=True))
        many = isinstance(loops, list) and (isinstance(loops[0], list) or (isinstance(loops[0], tuple) and loops[0][0] == 'C'))
        return [f(q) for q in loops] if many else f(loops)

    def ab(self, axis, a, b):
        return (a, b) if axis == 'xy' or not self.b else (-b, -a)

    def pt(self, q):
        return (-q[0], -q[1], q[2]) if self.b else q

    def ext(self, axis, loops, a, b, op=JOIN, name=None):
        self.p.ext(axis, self.lp(axis, loops), *self.ab(axis, a, b), op, name=name)

    def cut(self, axis, loops, a, b, name=None):
        self.p.cut(axis, self.lp(axis, loops), *self.ab(axis, a, b), name=name)

    def hole(self, at, into, d, depth, name=None, **k):
        pts = [self.pt(q) for q in (at if isinstance(at, list) else [at])]
        self.p.hole(pts, _FLIP[into] if self.b else into, d, depth, name=name, **k)

    def edges(self, fn):
        t = (lambda b: [-b[3], -b[4], b[2], -b[0], -b[1], b[5]]) if self.b else (lambda b: b)
        return self.p.edges(lambda e, b: fn(e, t(b)))

    def rim(self, at):
        return self.p.rim('y', -at if self.b else at)

    def fillet(self, sel, r, name=None, **k):
        self.p.fillet(sel, r, name, **k)

    def chamfer(self, sel, c, name=None, **k):
        self.p.chamfer(sel, c, name, **k)

    def tool(self, name):
        return Turned(self.p.tool(name), self.b)

    def combine(self, t, op=CUT, name=None):
        self.p.combine(t.p, op, name)


def box(u0, v0, u1, v1, r=0):
    return rect(min(u0, u1), min(v0, v1), max(u0, u1), max(v0, v1), r)


# ================================================================ the shell
def _outside(t):
    """outside shape: 45 degrees off the bed, a big round to the side, a small one to the face. The foot is cut flat"""
    c, yo = P.EDGE_C, P.YO
    t.ext('xz', rounded(P.outline()), 0, yo, NEW, name='Body')
    t.chamfer(t.rim(yo), c, 'Outside edge, 45 degrees')
    t.fillet(t.edges(lambda e, b: abs(b[1] - yo + c) < 1e-3 and abs(b[4] - yo + c) < 1e-3 and b[5] > 0), P.EDGE_R, 'Outside edge, big round')
    t.fillet(t.rim(yo), P.EDGE_r, 'Outside edge, small round', must=False)
    t.cut('xy', rect(-90, -1, 90, 60), -60, S.FOOT_Z0, name='Foot cut flat')


def _hollow(t):
    """motor room in the middle, one empty cell with two ribs in each flare"""
    y1, (x0, x1), (f0, f1), g = P.Y_IN, P.TUBE, P.FLOOR, P.GUSSET
    c = t.tool('Motor room')
    c.ext('xy', rounded([(-x0, -1), (x0, -1), (x0, y1, 7.0), (-x0, y1, 7.0)]), S.LEDGE_Z, f1, NEW, name='Motor room')
    t.combine(c, CUT, 'Motor room')
    c = t.tool('Flare cells')
    c.ext('xz', rounded(P.offset(P.outline(), P.WALL)), -1, y1, NEW, name='Inside of the flares')
    c.chamfer(c.rim(y1), 4.6, 'Follows the soft edge')
    c.ext('xz', [box(s * x1, 0, s * 90, f0) for s in (1, -1)], -2, y1 + 1, COMMON, name='Beside the motor room, under the floor')
    for x, y in zip(g['x'], g['y']):
        for s in (1, -1):
            c.cut('yz', [('M', (y, f0 + 1)), ('L', (y1 + 1, f0 + 1)), ('L', (y1 + 1, g['z'])), ('L', (y1 - 1.5, g['z'])), ('L', (y, f0 - 2)), ('L', (y, f0 + 1))], *sorted((s * x - g['t'] / 2, s * x + g['t'] / 2)), name='Rib under the floor')
    t.combine(c, CUT, 'Empty cells in the flares')


def _drive_room(t):
    xi, zc = P.XI, P.CHEEK_Z
    c = t.tool('Room for racks and jaws')
    c.ext('yz', rounded([(-1, P.FLOOR_Z), (P.CHEEK_Y, P.FLOOR_Z, 1.2), (P.CHEEK_Y, P.LIP_Z - .8), (P.CHEEK_Y - .8, P.LIP_Z), (-1, P.LIP_Z)]), -xi, xi, NEW, name='Room for racks and jaws')
    c.ext('yz', rounded([(P.CHEEK_Y - 1, zc), (P.ROOM_Y, zc, 1.2), (P.ROOM_Y, P.LIP_ROOT[1], 1.2), (P.LIP_ROOT[0], P.LIP_ROOT[1]), (P.CHEEK_Y - 1, P.LIP_ROOT[1])]), *P.CORNER_X, JOIN, name='Room for the blocks')
    q = t.tool('Inside of the shoulders')
    q.ext('xz', rounded(P.offset(P.outline(), P.END_WALL)), -2, 40, NEW, name='Inside of the shoulders')
    q.ext('xz', box(20, P.FLOOR_Z - 1, xi, P.LIP_Z), -2, P.WIN_Y, JOIN, name='Beside the window')
    c.combine(q, COMMON, 'Follows the shoulders')
    h, n = P.HAUNCH, 4
    for i in range(n):                                                 # steps of 0.5, 45 degrees, print without support
        z = h['c'] + h['d'] * (n - 1 - i) / n
        c.cut('xz', rounded([(-xi - 1, z - xi - 1), (P.LIP_Z + 1 - z, P.LIP_Z + 1), (-xi - 1, P.LIP_Z + 1)]), h['y'][0], h['y'][1] - .5 * i, name=f'Thicker corner over the end of the jaw {i + 1}')
    t.combine(c, CUT, 'Room for racks and jaws')
    k = P.CHEEK_POCKETS
    q = [box(a, k['z'][0], b, k['z'][1], 1.5) for a, b in k['mid'] if not any(a - 3 < x < b + 3 for x, y in P.MP_IN[t.b])] + [box(s * a, P.FLOOR_Z, s * b, k['z'][1], 1.5) for a, b in k['out'] for s in (1, -1)]
    t.cut('xz', q, P.CHEEK_Y - 1, k['y'], name='Pockets in the cheek, save weight')
    w = P.RAIL_W / 2
    t.cut('xz', rect(-xi, P.RAIL_Z - w, P.RAIL_END, P.RAIL_Z + w), P.CHEEK_Y - 1, P.RAIL_Y, name='Groove of the rail')
    # window for the own jaw, slot on top
    t.cut('yz', rounded([(-1, P.WIN_Z), (P.WIN_Y, P.WIN_Z, P.WIN_R), (P.WIN_Y, P.LIP_Z), (-1, P.LIP_Z)]), xi - 6, P.W + 1, name='Window for the jaw')
    t.cut('yz', rect(-1, P.DECK['z'][0] - P.DECK['c'], P.LIP_Y, P.TOP_Z + 1), -P.W - 1, P.W + 1, name='Slot on top')
    x, r, q = P.LIP_END
    k = 1 - math.sqrt(.5)
    t.cut('xy', [('M', (P.W + 1, -1)), ('L', (x - r, -1)), ('L', (x - r, P.LIP_Y)), ('A', (x - r * k, P.LIP_Y + r * k), (x, P.LIP_Y + r)), ('L', (x, P.WIN_Y - q)), ('A', (x + q * k, P.WIN_Y - q * k), (x + q, P.WIN_Y)), ('L', (P.W + 1, P.WIN_Y)), ('L', (P.W + 1, -1))],
          P.LIP_Z - .01, P.TOP_Z + 1, name='End of the lip beside the window')
    q = P.STOP
    (a, b), x = q['y'], q['x']
    t.cut('xy', rounded([(xi - 1, a - (x - xi) - 1), (x, a, q['r']), (x, b, q['r']), (xi - 1, b)]), *q['z'], name='Pocket for the rubber stop, 45 degree roof')


def _ends(t):
    """closed end wall: notch for the deck, edge of the window of the other jaw, hole for the screw of the springs"""
    d, c_ = P.DECK, P.DECK['c']
    t.cut('yz', rect(-1, P.WIN_Z, P.WIN_IN, d['z'][0]), -P.W - 1, -P.XI + 1, name='Edge of the window of the other jaw')
    x, y, r = P.CLICK
    t.cut('xy', circle(-x, y, r), d['z'][0] - c_, d['z'][1] + c_, name='Notch for the tongue of the deck')
    y, z = P.SPRING
    e, r, c = D.END_PAD, P.PAD_ROOM, P.HAUNCH['c'] - P.XI
    q = t.tool('Thicker wall round the springs')
    q.ext('xz', rounded([(-P.XI - .5, P.PAD_Z), (-P.XI, P.PAD_Z), (-P.XI + e, P.PAD_Z + e), (-P.XI + e, c + e), (-P.XI - .5, c - .5)]), P.WIN_IN, P.PAD_Y, NEW, name='Thicker wall')
    q.cut('xy', rounded([(-P.XI, P.PAD_Y), (-P.XI + e + 1, P.PAD_Y - e - 1), (-P.XI + e + 1, P.PAD_Y + 1), (-P.XI, P.PAD_Y + 1)]), P.PAD_Z - 1, P.TOP_Z + 1, name='Starts at 45 degrees beside the rail, prints without support')
    q.cut('yz', rounded([(-1, z - r), (y, z - r), (y, z + r), (-1, z + r)]), -P.XI, -P.XI + e + 1, name='Way in for plug and springs')
    q.cut('yz', circle(y, z, r), -P.XI, -P.XI + e + 1, name='Room for plug and springs')
    q.cut('yz', rect(-1, d['z'][0] - c_, P.LIP_Y, P.TOP_Z + 1), -P.XI - 1, -P.XI + e + 1, name='Slot on top')
    t.combine(q, JOIN, 'Thicker wall round the springs')
    t.hole((-P.W, y, z), '+x', 3.4, P.W - P.XI + .1, head=6.6, name='M3 countersunk, springs')


def _cable(p):
    """rear wall: hole for the grommet and a short saddle. One cable tie holds the cable in the saddle, a second one sits round the cable alone, right behind the saddle: it is the stop when somebody pulls"""
    q, (x, z), y = P.SADDLE, P.CABLE, -P.Y_IN
    r = S.CABLE_D / 2
    p.ext('xz', rect(q['x'][0], z + 1.1, q['x'][1], z + r + 5.5, 1.0), y - .4, y + q['l'], name='Saddle for the robot cable')
    p.cut('xz', circle(x, z, r), y + 2.0, y + q['l'] + 1, name='Trough of the saddle')
    w, h = S.POST['tie']
    p.cut('yz', rect(y + q['tie'] - w / 2, z + r + 1.4, y + q['tie'] + w / 2, z + r + 1.4 + h, .4), q['x'][0] - 1, q['x'][1] + 1, name='Tunnel for the cable tie')
    p.cut('yz', rect(y + q['tie'] - w / 2, z - 4.5, y + q['tie'] + w / 2, z + r + 1.4 + h, .4), q['x'][0] - 1.6, q['x'][0], name='Way of the cable tie')
    S.cable_exit(p, P.CABLE, y_out=-P.YO, wall=P.SKIN, post=False)
    p.spin([('M', (0, 1.5)), ('L', (4.5, 1.5)), ('L', (4.5, 1.9)), ('L', (r, 1.9 + 4.5 - r)), ('L', (0, 1.9 + 4.5 - r)), ('L', (0, 1.5))], (x, y, z), '+y', CUT, name='Cone behind the grommet, prints without support')


def _shell(name, back):
    p = Part(name)
    t = Turned(p, back)
    _outside(t)
    _hollow(t)
    _drive_room(t)
    _ends(t)
    # long screws from the rear
    pos = [(s * x, z) for x, z in P.COLS for s in (1, -1)]
    q = t.tool('Tubes of the long screws')
    q.ext('xz', [circle(x, z, P.COL_R[back]) for x, z in pos], 0, P.Y_IN + .5, NEW, name='Tubes')
    if back:
        q.ext('xz', [circle(x, z, P.COL_SEAT) for x, z in pos], P.Y_IN - 3.0, P.Y_IN + .5, JOIN, name='Ring under the head')
    x, z = P.COLS[0]                                                   # the lower tube only touches the side wall in one line: a small web joins them
    for s in (1, -1):
        q.ext('xz', rounded([(s * (P.TUBE[1] - .4), z - 2), (s * x, z - 2), (s * x, z + 2), (s * (P.TUBE[1] - .4), z + 2)]), 0, P.Y_IN + .5, JOIN, name='Web to the side wall')
    pins = [(s * x, z) for x, z in P.PINS for s in (1, -1)]
    q.ext('xz', [circle(x, z, P.PIN_BOSS) for x, z in pins], 0, P.PIN_DEEP + 2.0, JOIN, name='Bosses of the dowels')
    r, y = P.PIN_BOSS, P.PIN_DEEP + 2.0
    (xa, za), (xb, zb) = P.PINS
    for s in (1, -1):                                                  # 45 degrees below the bosses, they grow out of side wall and floor
        q.ext('xy', rounded([(s * P.TUBE[0], y - .5), (s * (xa + r), y - .5), (s * (xa + r), y), (s * P.TUBE[0], y + xa + r - P.TUBE[0])]), za - r, za + r, JOIN, name='Slope below the lower boss')
        q.ext('yz', rounded([(y - .5, P.FLOOR_Z), (y - .5, zb - r), (y, zb - r), (y + P.FLOOR_Z - zb + r, P.FLOOR_Z)]), *sorted((s * (xb - r), s * (xb + r))), JOIN, name='Slope below the upper boss')
    b, (xl, zl) = P.BUTTRESS['y'], P.BUTTRESS['low']
    q.ext('xz', rounded([(xl, P.FLOOR_Z - .5), (P.W, P.FLOOR_Z - .5), (P.W, zl), (xl, zl)]), 0, P.Y_IN + .5, JOIN, name='Solid corner under the end wall')
    q.ext('xy', rounded([(P.XI - b, 0), (P.XI + .5, 0), (P.XI + .5, b), (P.XI, b)]), P.FLOOR_Z - .5, P.WIN_Z, JOIN, name='Wedge behind the end wall')
    c = t.tool('Inside the skin')
    c.ext('xz', rounded(P.offset(P.outline(), 1.2)), -1, P.YO - 1.2, NEW, name='Inside the skin')
    c.chamfer(c.rim(P.YO - 1.2), 6.0, 'Stays inside the soft edge')
    q.combine(c, COMMON, 'Stay inside the skin')
    t.combine(q, JOIN, 'Tubes of the long screws')
    if back:
        p.hole([(x, -P.YO, z) for x, z in pos], '+y', 3.4, 40, head=6.6, name='M3 countersunk, long screws')
    else:
        p.hole([(x, 0, z) for x, z in pos], '+y', 4.0, 4.7, name='M3 insert, long screws')
        for x, z in pos:
            p.spin([('M', (0, 3.5)), ('L', (1.65, 3.5)), ('L', (1.65, 5.6)), ('L', (P.COL_BORE, 5.6 + P.COL_BORE - 1.65)), ('L', (P.COL_BORE, P.Y_IN)), ('L', (0, P.Y_IN)), ('L', (0, 3.5))], (x, 0, z), '+y', CUT, name='Room for the tip, tube hollow')
    # foot and board
    yr = (0, P.Y_IN + .4) if not back else (-P.Y_IN - .4, 0)
    S.foot_pocket(p, P.BOARD_Y, y=yr, front_top=S.LEDGE_TOP, out='down')
    y = P.BOARD_Y + 23.2
    for s in (1, -1):                                                  # the board posts of S.board_seat get a steeper lower flank, 50 degrees
        t.ext('xy', rounded([(s * 32.2, y), (s * 37.6, y), (s * 37.6, y + 8.9), (s * 31.6, y + 1.4)]), S.BOARD_TOP, S.BOARD_TOP + 8, name='Flank of the board post')
    S.board_seat(p, P.BOARD_Y, y=yr, out='down')
    if back:
        _cable(p)
    x, y1, z1 = P.STRIP_WALL
    for s in (1, -1):                                                  # behind the metal strips
        t.ext('xy', rounded([(s * (P.TUBE[0] + .5), 0), (s * x, 0), (s * x, y1), (s * (P.TUBE[0] + .5), y1 + P.TUBE[0] + .5 - x)]), S.LEDGE_Z, z1, JOIN, name='Thicker wall behind the metal strip')
    k = P.PAD
    q = (k['y'][0], 31.0) if not back else (-31.0, -k['y'][1])           # ends where the round corner of the room begins
    p.ext('yz', rounded([(q[0], S.LEDGE_Z), (q[1], S.LEDGE_Z), (q[1], k['z']), (q[0], k['z'])]), k['x'], P.TUBE[0] + .5, name='Thicker wall beside the USB window')
    S.usb_window(p, P.BOARD_Y)                                         # after every block of this wall, or they fill the hole for the anchor of the flap again
    g, k = P.FOOT_RIB, P.CORNER_RIB
    yw, zt = P.Y_IN + .4, P.FLOOR_Z + .5
    for x in g['x'][back]:
        t.ext('yz', [('M', (g['y'], S.LEDGE_Z)), ('L', (yw, S.LEDGE_Z)), ('L', (yw, zt)), ('L', (g['y2'], zt)), ('L', (g['y2'], g['z'] + 1.6)), ('L', (g['y'], g['z'])), ('L', (g['y'], S.LEDGE_Z))],
              x - g['t'] / 2, x + g['t'] / 2, JOIN, name='Rib from the ledge up to the cheek')
    for s in (1, -1):
        t.ext('yz', [('M', (yw, k['z'][0])), ('L', (yw, zt)), ('L', (P.CHEEK_Y + .5, zt)), ('L', (P.CHEEK_Y + .5, P.FLOOR_Z)), ('L', (k['y'], P.FLOOR_Z)), ('L', (k['y'], k['z'][1])), ('L', (yw, k['z'][0]))], *sorted((s * k['x'] - k['t'] / 2, s * k['x'] + k['t'] / 2)), JOIN, name='Deep rib beside the motor')
    t.cut('xy', rect(-39, -40, 39, 0), -5, 60, name='Stops at the parting line')
    t.cut('xy', circle(0, 0, P.MOTOR_OUT), -1, S.LEDGE_Z + 8, name='Way out for the motor')
    t.cut('xy', [rounded([(x - 4.0, 20), (x + 4.0, 20), (x + 4.0, y + 3.6, 3.5), (x - 4.0, y + 3.6, 3.5)]) for x, y in P.MP_IN[back]], -1, S.LEDGE_Z + 8,
          name='Way for the screws of the motor plate')
    if not back:
        x0, x1, y1 = P.PLUG_WAY
        p.cut('xy', box(x0, 15, x1, y1, 3.0), -1, S.LEDGE_Z + 8, name='Way out for the motor plug')
        x0, x1, y1, z1 = P.PLUG_GROOVE
        p.cut('xy', rect(min(x0, x1), P.Y_IN - 1, max(x0, x1), y1), -1, z1, name='Groove for the corner of the motor plug')
    S.side_screws(p, y=[q for q in S.SIDE_Y if (q < 0) == back], strip=True)
    for q, d, n in ((pins[:2], 3.0, 'lower'), (pins[2:], 3.2 if back else 3.0, 'upper')):      # four tight dowels are too many: the upper two have 0.1 of air in the rear shell
        t.hole([(x, 0, z) for x, z in q], '+y', d, P.PIN_DEEP + .3, name='Dowel 3, ' + n)
    # inserts
    t.hole([(x, P.RAIL_Y, P.RAIL_Z) for x in P.RAIL_X], '+y', 4.0, P.INSERT, name='M3 insert, rail')
    t.cut('xz', [circle(x, P.RAIL_Z, P.MOUTH[0]) for x in P.RAIL_X], P.RAIL_Y - 1, P.RAIL_Y + P.MOUTH[1], name='Room for melted plastic at the mouth')
    t.hole([(x, y, P.FLOOR_Z) for x, y in P.MP_IN[back]], '+z', 3.6, P.MP_TIP, name='M3, motor plate')
    k = P.MP_SLOT                                                      # the nut slides in from the room of the racks, before anything else is in the shell
    h, b, yc = k['w'] / 2, k['bump'], P.CHEEK_Y
    t.cut('xy', [rounded([(x - h, yc - 1), (x - h, yc + .2), (x - h + b, yc + .5), (x - h + b, yc + .8), (x - h, yc + 1.1), (x - h, y + k['deep']), (x + h, y + k['deep']), (x + h, yc + 1.1), (x + h - b, yc + .8), (x + h - b, yc + .5), (x + h, yc + .2), (x + h, yc - 1)]) for x, y in P.MP_IN[back]],
          *k['z'], name='Slot for the M3 nut, small ribs hold it')
    q = [(D.RING_R * math.cos(math.radians(a)), D.RING_R * math.sin(math.radians(a))) for a in D.RING_A]
    q = [(x, y) for x, y in q if abs(y) + 3 > P.CHEEK_Y and (y < 0) == back]
    if q:                                                              # a screw head of the motor may stand 0.35 above the plate
        p.cut('xy', [circle(x, y, 3.1) for x, y in q], P.FLOOR_Z - 1, P.FLOOR_Z + .6, name='Room for a screw head of the motor')
    if not P.WORD_H:                                                   # strength calculation: no letters
        pass
    elif back:
        p.word('RAIL', (0, -P.YO, P.COLS[0][1]), '-y', P.MODEL_H)
    else:
        p.word('OLGA', (0, P.YO, P.WORD_Z), '+y', P.WORD_H)
    return p.done()


def front_shell():
    return _shell('Front Shell', False)


def back_shell():
    return _shell('Back Shell', True)
