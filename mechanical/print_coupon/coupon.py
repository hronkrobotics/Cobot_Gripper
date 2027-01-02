"""Fit coupons for OLGA Link, OLGA Rail and OLGA Iris. What to do with the prints: README.md

    python cadkit/printing.py print_coupon/link         checks, slices and writes link/print/
    python cadkit/printing.py print_coupon/rail         the same for the other hands: rail, iris
    python print_coupon/coupon.py link                  measures the holes in the pieces and compares them with the bought parts
    python print_coupon/coupon.py link picture          makes coupon_link.jpg (needs the second Python of cadkit/photo.py)

Every numbered piece is CUT OUT of the real part: the part script of the hand draws the whole shell, arm or finger, a box takes a small piece out of it,
and it is laid on the bed the same way up as the real part. Sizes of holes and seats are not typed here a second time, only the place of a few boxes. After a change in the hand run the commands again.
Added by this script are only: flat strips with the numbers, plates and walls to hold a piece during the glue test, the rows of holes, and one round
opening behind the glued bearing.
This script works with the local back end only (build123d), not inside Fusion.

Not on the coupon: the hex sleeves of the lever plates of OLGA Link (the same lying hole as 13, with more play: try one in the real arm before you mix the glue), its inserts for the motor plate (same hole as 10,
more plastic round it), its Spring Post and Spring Tube (a lot of play, put the real parts together by hand first), the door, the parting line of the shells and the deck of OLGA Rail (0.1 to 0.3 mm of play, a file
corrects them), soft guards, grommet, caps and stops (they fit in any case), and long parts that bend up at the corners (look at the first shell on a flat table). The groove of the rail is only 30 mm long here,
so it does not show if the full 151 mm are straight.
Loads of the glue test: each joint gets about twice the highest load that we calculated for the hand. Pin 13: 22 N/mm2 (10.5 in an arm at 100 N grip, mechanical/link/calc.py). Foot Strip: 3.0 N/mm2 (1.5 with
100 N from the side at a fingertip of OLGA Rail, 310 N on 206 mm2, mechanical/rail/fem_body.py). Bearing 12: 0.39 N/mm2 along its axis (0.2, mechanical/link/fem_body.py)."""
import hashlib
import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MECH = os.path.dirname(HERE)
for _d in (os.path.join(MECH, 'cadkit'), os.path.join(MECH, 'common')):
    if _d not in sys.path:
        sys.path.append(_d)
import cadkit_local                                                    # noqa: E402,F401
import asm                                                             # noqa: E402
import fx_local as fx                                                  # noqa: E402
from build123d import Plane, Vector, export_brep, import_brep, import_step       # noqa: E402
from printing import turn, vec                                         # noqa: E402
from shapes2d import circle, hull, rect                                # noqa: E402

STRIP_T = 0.8                                                          # strips with the numbers
DIGIT, CUT_IN = 3.6, 0.4                                               # height of the numbers, how deep they are cut
STEP = 0.05                                                            # from hole to hole in a row
EASE = 0.5                                                             # the rows are open at the bed. The first layer spreads there, so the edge is broken


# ================================================================ the real parts
class Hand:
    """the part scripts of one hand. All hands use the same file names, so only one hand can be open in one run of Python"""

    def __init__(self, name):
        self.name, d = name, os.path.join(MECH, name)
        if d not in sys.path:
            sys.path.insert(1, d)
        self.D, self.P, self.S = (importlib.import_module(m) for m in ('params', 'params_body', 'olga_shared'))
        if os.path.dirname(os.path.abspath(self.D.__file__)) != d:
            raise RuntimeError(f'params.py comes from {self.D.__file__}, not from {d}')
        self.got = {}

    def part(self, make, name):
        """real part as a solid. make = 'module.function' as in the table of the hand"""
        if name not in self.got:
            f = os.path.join(asm.CACHE, 'coupon_' + stamp(self.name, make) + '.brep')
            kit = self.kept(make)
            if os.path.exists(f) or os.path.exists(kit):
                self.got[name] = import_brep(f if os.path.exists(f) else kit)
            else:
                m, fn = make.split('.')
                getattr(importlib.import_module(m), fn)()
                s = fx.REG[name]
                os.makedirs(asm.CACHE, exist_ok=True)
                export_brep(s, f + f'.{os.getpid()}')
                os.replace(f + f'.{os.getpid()}', f)
                self.got[name] = s
        return self.got[name]

    def kept(self, make):
        """the file in which cadkit/asm.py keeps this part after a check of the whole hand. It saves minutes"""
        before, asm.GRIP = getattr(asm, 'GRIP', None), os.path.join(MECH, self.name)
        try:
            return os.path.join(asm.CACHE, asm.made_key(make) + '.brep')
        finally:
            asm.GRIP = before


def stamp(which, make=''):
    """changes when any script changes that can change a coupon of this hand"""
    h = hashlib.sha1(make.encode())
    for d in (which, 'common', 'print_coupon', 'cadkit') if not make else (which, 'common', 'cadkit'):
        for f in sorted(os.listdir(os.path.join(MECH, d))):
            if f.endswith('.py') and (d != 'cadkit' or f in ('fx_local.py', 'shapes2d.py')) and not f.startswith(('calc', 'fem_', 'arm_fem', 'table', 'tools', 'make_', 'assembly')):
                h.update(f.encode() + open(os.path.join(MECH, d, f), 'rb').read())
    return h.hexdigest()[:16]


# ================================================================ cutting and laying out
def one(s, what):
    so = list(s.solids()) if s is not None else []
    if not so:
        raise RuntimeError(f'{what}: the box is empty, the real part has moved')
    big = max(so, key=lambda q: q.volume)
    lost = sum(q.volume for q in so) - big.volume
    if lost > 0.05 * big.volume:
        raise RuntimeError(f'{what}: the box holds {len(so)} loose pieces, the real part has moved')
    return big


class Piece:
    """a small box cut out of a real part, then turned the way the real part is printed. x, y, z = ranges of the box in the frame of the part.
    up = print direction as in the table of the hand, spin = turn on the bed in degrees. to(point) gives the place of a point of the real part on the bed"""

    def __init__(self, part, up, x, y, z, spin=0, what='piece', tube=None):
        b = fx.Part('Box')
        b.ext('xy', rect(x[0], y[0], x[1], y[1]), *z, fx.NEW)
        if tube:                                                       # round piece: axis and middle, as wide as the box
            c = fx.Part('Tube')
            q = dict(x=x, y=y, z=z)
            u, v = [q[k] for k in tube]
            c.ext(tube, circle(sum(u) / 2, sum(v) / 2, (u[1] - u[0]) / 2), -200, 200, fx.NEW)
            b.shape = one(b.shape.intersect(c.shape), what)
        self.shape = one(part.intersect(b.shape) if not isinstance(part, fx.Part) else part.shape.intersect(b.shape), what)
        self.what, self.box = what, (x, y, z)
        self.M, self.o = turn(vec(up)), (0.0, 0.0, 0.0)
        self.spin(spin)

    def spin(self, deg):
        M, c, s = self.M, math.cos(math.radians(deg)), math.sin(math.radians(deg))
        self.R = [[c * M[0][k] - s * M[1][k] for k in range(3)], [s * M[0][k] + c * M[1][k] for k in range(3)], list(M[2])]
        return self

    def face(self, side, to='+y'):
        """turns the piece on the bed until `side` of the real part ('+x' ... '-z') looks to `to` on the bed"""
        v, w = vec(side), vec(to)
        a = [sum(self.M[i][k] * v[k] for k in range(3)) for i in range(2)]
        return self.spin(round(math.degrees(math.atan2(w[1], w[0]) - math.atan2(a[1], a[0]))))

    def _loc(self):
        r = self.R
        # columns of the turn are the images of x and z
        return Plane(origin=self.o, x_dir=(r[0][0], r[1][0], r[2][0]), z_dir=(r[0][2], r[1][2], r[2][2])).location

    def to(self, q):
        return tuple(sum(self.R[i][k] * q[k] for k in range(3)) + self.o[i] for i in range(3))

    def size(self):
        b = self.moved().bounding_box()
        return b.min.X, b.min.Y, b.min.Z, b.max.X, b.max.Y, b.max.Z

    def moved(self):
        return self.shape.moved(self._loc())

    def at(self, left=None, bottom=None, right=None, top=None, mid=None):
        """lays the piece on the bed: its left (or right, or middle) edge at x, its bottom or top edge at y"""
        self.o = (0.0, 0.0, 0.0)
        a = self.size()
        dx = left - a[0] if left is not None else right - a[3] if right is not None else mid - (a[0] + a[3]) / 2
        dy = bottom - a[1] if bottom is not None else top - a[4]
        self.o = (dx, dy, -a[2])
        return self


class Plate(fx.Part):
    """one body of the coupon"""

    def add(self, *pieces):
        for q in pieces:
            self.shape = q.moved() if self.shape is None else self.shape.fuse(q.moved()).clean()

    def slab(self, x0, y0, x1, y1, t=STRIP_T, r=0, name='Strip for the numbers'):
        self.ext('xy', rect(x0, y0, x1, y1, r), 0, t, fx.NEW if self.shape is None else fx.JOIN, name=name)

    def numbers(self, items, t=STRIP_T, size=DIGIT):
        """[(text, x, y)] cut into the upper face at height t"""
        self.text('xy', items, t, CUT_IN, 1, size, 'Numbers')


def hole_row(name, sizes, pitch, wall, high, digit=3.2):
    """round holes that stand on the bed, in two rows with a strip between them that carries their sizes"""
    p = Plate(name)
    n = math.ceil(len(sizes) / 2)
    r = max(sizes) / 2 + wall
    h = 2 * digit + 2.2
    off = h / 2 + r - .5
    at = [((k % n) * pitch, off if k < n else -off, d) for k, d in enumerate(sizes)]
    p.slab(-r + 1, -h / 2, (n - 1) * pitch + r - 1, h / 2)
    p.ext('xy', [circle(u, v, r) for u, v, _ in at], 0, high, fx.JOIN, name='Walls round the holes')
    p.cut('xy', [circle(u, v, d / 2) for u, v, d in at], -1, high + 1, name='Holes')
    for u, v, d in at:
        p.spin(fx.rounded([(0, -1), (d / 2 + EASE, -1), (d / 2 + EASE, 0), (d / 2, EASE), (0, EASE)]), (u, v, 0), '+z', fx.CUT, 'Edge at the bed')
    p.numbers([(f'{d:.2f}', u, (digit / 2 + .5) * (1 if v > 0 else -1)) for u, v, d in at], size=digit)
    return p


class Row:
    """a row of round holes along the edge of a strip. kind 'lying': holes of `deep` through a bar that stands on its edge, 'standing': small tubes"""

    def __init__(self, sizes, kind, wall, deep, pitch):
        self.sizes, self.kind, self.wall, self.deep, self.pitch = sizes, kind, wall, deep, pitch
        self.r = max(sizes) / 2 + wall
        self.n = len(sizes)

    def at(self, left, bottom=None, top=None):
        self.x = [left + self.pitch * (k + .5) for k in range(self.n)]
        w = self.deep if self.kind == 'lying' else 2 * self.r
        self.y = (bottom, bottom + w) if bottom is not None else (top - w, top)
        return self

    def size(self):
        h = 2 * self.r if self.kind == 'lying' else self.deep
        return self.x[0] - self.pitch / 2, self.y[0], 0, self.x[-1] + self.pitch / 2, self.y[1], h

    def put(self, p):
        if self.kind == 'lying':
            p.ext('xz', [hull([(x, self.r, self.r) for x in (self.x[0], self.x[-1])] + [(x + s * .4 * self.r, .5, .5) for x, s in ((self.x[0], -1), (self.x[-1], 1))])], *self.y, fx.JOIN, name='Bar')
            p.cut('xz', [circle(x, self.r, d / 2) for x, d in zip(self.x, self.sizes)], self.y[0] - 1, self.y[1] + 1, name='Holes')
        else:
            y = sum(self.y) / 2
            p.ext('xy', [circle(x, y, self.r) for x in self.x], 0, self.deep, fx.JOIN, name='Tubes')
            p.cut('xy', [circle(x, y, d / 2) for x, d in zip(self.x, self.sizes)], -1, self.deep + 1, name='Holes')
            for x, d in zip(self.x, self.sizes):
                p.spin(fx.rounded([(0, -1), (d / 2 + EASE, -1), (d / 2 + EASE, 0), (d / 2, EASE), (0, EASE)]), (x, y, 0), '+z', fx.CUT, 'Edge at the bed')


SPOT = {}                                                              # number: (body, highest point in the middle of the piece), for the labels in the picture


def spot(no, body, a, y=.5):
    SPOT[str(no)] = body, ((a[0] + a[3]) / 2, a[1] + y * (a[4] - a[1]), a[5])


def comb(name, upper, lower, gap=1.6, width=8.8):
    """a strip with numbers, pieces stand along both of its edges. upper, lower = [(number, Piece or Row), ...] from left to right"""
    p, lab, small, x1 = Plate(name), [], [], 0.0
    for side, q in ((1, upper), (-1, lower)):
        x = 0.0
        for no, piece in q:
            piece.at(left=x, **(dict(bottom=width / 2 - .3) if side > 0 else dict(top=-width / 2 + .3)))
            a = piece.size()
            spot(no, name, a)
            if isinstance(piece, Row):
                small += [(f'{d:.2f}', u, side * 2.15) for u, d in zip(piece.x, piece.sizes)]
            else:
                lab.append((str(no), (a[0] + a[3]) / 2, side * 2.15))
            x = a[3] + gap
        x1 = max(x1, x - gap)
    p.slab(0, -width / 2, x1, width / 2)
    p.add(*[q for _, q in upper + lower if isinstance(q, Piece)])
    for _, q in upper + lower:
        if isinstance(q, Row):
            q.put(p)
    p.numbers(lab)
    if small:
        p.numbers(small, size=3.0)
    return p


def loose(name, no, piece, w=7.0):
    """one piece that must be put into another one, with its number on a small tab"""
    p = Plate(name)
    piece.at(mid=0, bottom=0)
    a = piece.size()
    spot(no, name, a)
    p.slab(-w / 2, -DIGIT - 1.6, w / 2, .6)
    p.add(piece)
    p.numbers([(no, 0, -DIGIT / 2 - .8)])
    return p


def table(which):
    """PARTS and CH for the kit. The name of a part function carries the stamp of the scripts, so the kit sees when the hand has changed"""
    n, P, ch = stamp(which), {}, []
    hand(which)
    for name, (f, mat, at) in LIST[which].items():
        P[name] = dict(make=f'coupon.{f}__{n}', kind='printed', mat=mat, up=UP.get(name, 'z'), brim=0)
        ch.append(('body', name, ((float(at[0]), float(at[1]), 0.0), *LYING.get(name, FLAT)), 1))
    return P, ch


def __getattr__(name):
    f, _, n = name.partition('__')
    if n and f in globals():
        return globals()[f]
    raise AttributeError(name)


_H = {}


def hand(name):
    if not _H:
        _H[name] = Hand(name)
    if name not in _H:
        raise RuntimeError('only one hand in one run of Python')
    return _H[name]


# ================================================================ pieces that both hands have
def finger_pieces(H):
    f = H.part('fingers.hard_finger_62', 'Hard Finger 62')
    F = importlib.import_module('fingers')
    y0 = -F.Y
    key = Piece(f, 'y', (F.KEY_X - 4.6, F.FOOT_X), (y0, y0 + 5.0), (-F.KEY_H - 1, 4.0), what='finger key')
    z, w = F.GROOVE['z'][62][0], F.GROOVE['w']
    pad = Piece(f, 'y', (F.PAD_T - 1, F.PAD_T + F.GROOVE['d'] + 2.6), (F.Y - 6.0, F.Y + 1), (z - w - 1.4, z + w + 1.4), what='pad groove')
    return key.face('-z'), pad.face('-x', '-y')


GLUE_L, GLUE_GAP = 3.5, 1.0                                            # glue test of the Foot Strip: length of the glued end, air left below it


PLATE_T = 2.2                                                          # plate under it, exactly as thick as the plastic below the pocket: thicker, it would fill the pocket
BACK = 4.5                                                             # extra plastic behind the pocket: the load pulls beside the wall and bends it, across the layers


def strip_piece(H, shell, up):
    """end of the pocket of a Foot Strip with the wall behind it"""
    S = H.S
    s = 1 if up == '-y' else -1
    end = abs(S.SIDE_Y[0]) + S.STRIP['l'] / 2 + S.STRIP['gap']
    top = S.SIDE_Z + S.SIDE_UP + S.STRIP['h'] / 2 + S.STRIP['gap']
    return Piece(shell, up, (S.FOOT_X - 4.4, S.FOOT_X + 1), sorted((s * (end - GLUE_L - GLUE_GAP), s * (end + PLATE_T))), (S.FOOT_Z0, top + 2.2), what='pocket of the Foot Strip').face('+x')


def strip_test(name, no, piece, H):
    """the piece on a plate that lies over a gap, the strip is pulled straight away from the plate"""
    S, t = H.S, PLATE_T
    p = Plate(name)
    piece.at(mid=0, bottom=0)
    a = piece.size()
    y = a[4] - S.STRIP['t'] / 2                                        # middle of the strip = middle of the plate
    w = 10.6
    p.slab(-w, a[1] - BACK, w, y + 5.6, t)
    p.add(piece)
    p.ext('xy', rect(a[0], a[1] - BACK, a[3], a[1] + .3), 0, a[5], fx.JOIN, name='Stiff back')
    p.numbers([(no, 8.2, y)], t)
    spot(no, name, a, .8)
    return p


def usb_piece(H, shell, up):
    """hole for the anchor of the USB flap and the end of the window"""
    S, P = H.S, H.P
    g = S._flap_dir(P.BOARD_Y)
    y, z = P.BOARD_Y + S.USB_V + g * S.FLAP['anchor'], S.usb_z()
    return Piece(shell, up, (S.FOOT_X - 4.6, S.FOOT_X + 1), sorted((y - 5.2, y + 5.2)), (z - 4.6, z + 4.6), what='anchor hole of the USB flap').face('+x')


def pad_piece():
    """printed in TPU: the end of the soft pad with the rib that slides into the groove"""
    H = next(iter(_H.values()))
    F = importlib.import_module('fingers')
    pad = H.part('fingers.tpu_pad_62', 'TPU Pad 62')
    z, w = F.GROOVE['z'][62][0], F.GROOVE['w']
    p = Plate('Pad End')
    p.add(Piece(pad, 'x', (-1, 9), (F.Y - 11, F.Y + 1), (z - w - 2, z + w + 2), what='rib of the pad').at(mid=0, bottom=0))
    return p.done()


def usb_flap():
    return importlib.import_module('olga_shared_parts').usb_flap()




# ================================================================ OLGA Link
def link_all():
    """number: Piece"""
    H = hand('link')
    D, P = H.D, H.P
    front, back = H.part('parts_body.front_shell', 'Front Shell'), H.part('parts_body.back_shell', 'Back Shell')
    door, kn = H.part('parts_body.rear_door', 'Rear Door'), H.part('parts_arm.knuckle', 'Knuckle Seat')
    outer = H.part('parts_arm.outer_arm_right', 'Outer Arm Right')
    q = {}
    x, z = D.B
    w = P.BRG_R + 1.6
    q['seat'] = Piece(front, '-y', (x - w, x + w), (P.CF, P.YF), (z - w, z + w), what='seat of a 688', tube='xz')
    x, z = P.SHOULDER[0]
    w = P.POST_R + 2.1
    q['socket'] = Piece(back, 'y', (x - w, x + w), (P.POST_Y - 1.4, P.POST_Y + 6.6), (z - w, z + w), what='socket')
    w = P.POST_R + 1
    q['post'] = Piece(front, '-y', (x - w, x + w), (P.POST_Y, P.POST_Y + 7.4), (z - w, z + w), what='post with insert')
    _, y, z = P.DOOR_SCREWS[0]
    q['door'] = Piece(door, 'y', P.LUG_X, (y - 4.4, y + 3.6), (z - 4.0, z + 3.6), what='lug of the door').face('+x')
    q['eye'] = Piece(outer, '-x', (-D.EYE, D.EYE - .6), (-D.TIP_Y, -D.TIP_IN), (D.R - 8.2, D.R + 8.2), what='tip of an arm').face('+y')
    w = D.PIN_D / 2 + 3.4
    q['pin8'] = Piece(outer, '-x', (-w, D.EYE), (D.ARM_B, D.ARM_B + 8.0), (-w - 1.2, w - .8), what='hole of pin 8').face('-y')         # down to the real bed: the walls round the hole must be nearly as thick as in the arm
    x = importlib.import_module('fingers').SX
    q['m5'] = Piece(kn, 'y', (x - 7.4, x + 7.4), (-7.6, 7.4), (-8.2, 0), what='slot of the M5 nut')          # with the two ribs that hold the nut
    q['pin5'] = Piece(kn, 'y', (D.T_PAD - 4.2, D.T_PAD + 4.2), (-D.KN_BED, -D.KN_BED + 6.0), (-D.H_SEAT - 4.2, -D.H_SEAT + 4.2), what='pin 5')
    x = importlib.import_module('fingers').KEY_X
    q['slot'] = Piece(kn, 'y', (x - 5.4, x + 6.1), (-D.KN_BED, -D.KN_BED + 5.0), (-4.6, 0), what='key slot').face('+z')      # stiff walls, else the slot opens like a spring
    q['key'], q['pad'] = finger_pieces(H)
    q['strip'] = strip_piece(H, front, '-y')
    q['usb'] = usb_piece(H, back, 'y')
    return q


def link_holes():
    d = 2 * hand('link').P.BRG_R
    return hole_row('Holes 16', [round(d + k * STEP, 2) for k in range(-1, 4)], 19.6, 1.2, 1.8).done()


def link_comb():
    q = link_all()
    d = hand('link').D.PIN_D
    pins = Row([round(d + k * STEP, 2) for k in (-1, 1, 2)], 'lying', 1.1, 2.6, 9.6)
    return comb('Pieces', [(5, q['eye']), (6, q['m5']), (7, q['door']), (8, q['slot']), (4, q['usb'])],
                [(9, q['socket']), (11, q['pin5']), (2, q['pad']), (0, pins)]).done()


def link_seat():
    """seat of a 688 with two tabs, for the glue test. The cord goes through the opening behind the bearing"""
    H, q = hand('link'), link_all()['seat']
    p, P = Plate('Seat 12'), H.P
    c = q.at(mid=0, bottom=0).to((H.D.B[0], P.YF, H.D.B[1]))
    a = q.size()
    p.slab(a[0] - 5.0, c[1] - 6, a[3] + 5.0, c[1] + 6, 2.0)
    p.cut('xy', circle(c[0], c[1], P.BRG_R + 1), -1, 9, name='Room for the piece')
    p.add(q)
    p.cut('xy', circle(c[0], c[1], P.BRG_FREE - .4), -1, 3, name='Way for the cord')
    p.numbers([('12', a[3] + 2.4, c[1])], 2.0)
    spot(12, 'Seat 12', a, .1)
    return p.done()


def link_pin():
    """hole of pin 8 for the glue test. It is printed like the arm and loaded like the arm, along the layers: for the test it lies on its side on a board.
    The wall behind it takes one wood screw and stops the pin"""
    q, t = link_all()['pin8'], 4.2
    p = Plate('Pin 13')
    a = q.at(mid=0, bottom=0).size()
    x, y, h = a[0], a[4], 12.0
    p.add(q)
    p.ext('xy', rect(x, y - 2.5, x + 2.2, y + .1), 0, h, fx.JOIN, name='Fills the soft edge of the arm')
    p.ext('xy', rect(x, y - .02, x + t, y + 13.0), 0, h, fx.JOIN, name='Wall for the wood screw')
    p.ext('xy', rect(x, y - .02, x + 9.0, y + 3.6), 0, h, fx.JOIN, name='Stop for the pin, it also stiffens the wall')
    p.cut('yz', circle(y + 8.6, h / 2, 2.2), x - 1, x + t + 1, name='Wood screw')
    p.ext('xy', rect(x + t - .3, y + 3.0, x + t + 7.4, y + 8.8), 0, STRIP_T, fx.JOIN, name='Strip for the number')
    p.numbers([('13', x + t + 3.7, y + 6.1)])
    spot(13, 'Pin 13', a)
    return p.done()


def link_strip():
    return strip_test('Strip 3', '3', link_all()['strip'], hand('link')).done()


def link_key():
    return loose('Key 1', '1', link_all()['key']).done()


def link_post():
    return loose('Post 10', '10', link_all()['post']).done()


# ================================================================ OLGA Rail
def rail_all():
    H = hand('rail')
    D, P = H.D, H.P
    front, back = H.part('parts_body.front_shell', 'Front Shell'), H.part('parts_body.back_shell', 'Back Shell')
    nose, plug = H.part('parts_drive.nose', 'Nose'), H.part('parts_drive.spring_plug', 'Spring Plug')
    q = {}
    a, b = sorted(sorted(P.RAIL_X, key=abs)[:2])
    q['rail'] = Piece(front, '-y', (a - 5, b + 5), (P.ROOM_Y - 1, P.YO), (P.RAIL_Z - 7.2, P.RAIL_Z + 7.2), what='rail groove')
    x, y = P.MP_IN[0][0]
    q['nut'] = Piece(front, '-y', (x - 5, x + 5), (P.CHEEK_Y - 1, y + 3.2), (P.FLOOR_Z, P.MP_SLOT['z'][1] + 1.8), what='nut slot')
    x, z = P.PINS[0]
    q['dowel'] = Piece(front, '-y', (x - 4, x + 4), (0, P.PIN_DEEP + 1.4), (z - 4, z + 4), what='dowel hole')
    x, z, N = D.NOSE_SCREW[0], D.NOSE_SCREW[1][1], D.NOSE
    q['nose'] = Piece(nose, '-x', (x - 4.0, N['x'][1] + 1), (N['y'][1] - 6.1, N['y'][1] + 1), (z - 3.7, N['z'][1] + 1), what='insert in the nose').face('+y')
    q['plug'] = Piece(plug, 'z', (-9, 9), (-9, 9), (-1, 12), what='spring plug')
    x, z = P.COLS[1]
    q['column'] = Piece(front, '-y', (x - 4.6, x + 4.6), (-1, 5.6), (z - 4.6, z + 4.6), what='column')
    q['key'], q['pad'] = finger_pieces(H)
    q['strip'] = strip_piece(H, front, '-y')
    q['usb'] = usb_piece(H, back, 'y')
    x, y = (abs(v) for v in H.S.BOARD_HOLES[0])
    y = P.BOARD_Y - y
    q['m2'] = Piece(back, 'y', (x - 3.6, x + 3.2), (y - 4.2, y + 4.2), (H.S.BOARD_TOP, H.S.BOARD_TOP + 7.4), what='M2 post').face('-z')
    return q


def rail_comb():
    q = rail_all()
    d = 2 * hand('rail').P.PIN_R
    pins = Row([round(d + k * STEP, 2) for k in range(-1, 6)], 'standing', 1.6, 6.0, 9.6)
    return comb('Pieces', [(5, q['rail']), (6, q['nut']), (7, q['dowel']), (8, q['column']), (9, q['nose']), (4, q['usb']), (10, q['m2'])], [(2, q['pad']), (0, pins)]).done()


def rail_plug():
    p = Plate('Spring Plug')
    p.add(rail_all()['plug'].at(mid=0, bottom=0))
    return p.done()


def rail_strip():
    return strip_test('Strip 3', '3', rail_all()['strip'], hand('rail')).done()


def rail_key():
    return loose('Key 1', '1', rail_all()['key']).done()


# ================================================================ OLGA Iris
def iris_all():
    H = hand('iris')
    D, P, S = H.D, H.P, H.S
    body, crown = H.part('parts_body.body', 'Body'), H.part('parts_body.crown', 'Crown')
    arm, sector = H.part('parts_drive.arm', 'Arm'), H.part('parts_drive.sector', 'Sector')
    up, q = '-z', {}                                                   # all four are printed with their upper face on the bed
    x, y = P.polar(D.R, D.PIVOTS[0])
    w = P.TOP_SEAT + 1.6
    q['big'] = Piece(crown, up, (x - w, x + w), (y - w, y + w), (D.TOP_BRG[1] - 4.0, D.TOP_BRG[1] + 1.2), what='seat of a 6805', tube='xy')
    w = P.LOW_SEAT + 1.6
    q['small'] = Piece(body, up, (x - w, x + w), (y - w, y + w), (D.LEDGE - 1.4, D.LOW_BRG[1] - .4), what='seat of a 6802', tube='xy')
    w = D.NECK[1] + .4
    q['neck'] = Piece(arm, up, (-w, w), (-w, w), (D.NECK_END - 3.0, D.NECK_END + 4.6), what='neck of the arm', tube='xy')
    w = D.KEY['r'][1] + 2.4
    q['grooves'] = Piece(sector, up, (-w, w), (-w, w), (D.SEC_Z[1] - 4.0, D.SEC_Z[1] + 1), what='grooves of the sector', tube='xy')
    w = D.SHAFT[0]
    q['end'] = Piece(sector, up, (-w, w), (-w, w), (D.LOW_BRG[0] - 1.4, D.LOW_BRG[1] + 1.0), what='lower end of the sector', tube='xy')
    q['teeth'] = Piece(sector, up, (-10.9, 10.9), (-D.RS - D.M - 1, -D.RS + 6.5), (D.SEC_Z[1] - 6.0, D.SEC_Z[1] + 1), what='five teeth').face('-y')
    w = D.TIP_R + .2
    q['socket'] = Piece(arm, up, (D.L - w, D.L + w), (-w, w), (D.ARM_Z[0] - 1, D.CORE_Z + 4.6), what='socket of a finger').face('+x')
    x, y = P.polar(P.SCREW_R, P.SCREW_A[2])
    w = P.SCREW_BOSS[0] - .1                                           # without the walls round it. Exactly on its face the cut would fail
    q['m4'] = Piece(body, up, (x - w, x + w), (y - w, y + w), (P.SCREW_BOSS[1] - 1, P.SEAM + 1), what='boss with the long insert', tube='xy')
    x, y = P.polar(*D.MP_EARS[0])
    q['m3'] = Piece(body, up, (x - 4.6, x + 4.6), (y - 4.4, y + 4.4), (D.MP_TOP, P.SEAM + 1), what='plate with an M3 insert')
    x, y = (abs(v) for v in S.BOARD_HOLES[0])
    q['m2'] = Piece(body, up, (P.POST['x'] - .5, x + 3.0), (P.BOARD_Y + y - P.POST['y'], P.BOARD_Y + y + P.POST['y']), (S.BOARD_TOP, S.BOARD_TOP + 7.4), what='post of the board')
    # one end of the pocket of a Foot Strip, the wall behind it stands upright like in the body
    end, top = S.SIDE_Y[0] + S.STRIP['l'] / 2 + S.STRIP['gap'], S.SIDE_Z + S.SIDE_UP + S.STRIP['h'] / 2 + S.STRIP['gap']
    q['strip'] = Piece(body, up, (S.FOOT_X - 4.4, S.FOOT_X + 1), (end - GLUE_L - GLUE_GAP, end + PLATE_T), (S.FOOT_Z0, top + 2.2), what='pocket of the Foot Strip').face('+x', '-y')
    return q


def iris_holes():
    d = 2 * hand('iris').P.LOW_SEAT
    p = hole_row('Holes 24', [round(d + k * STEP, 2) for k in range(-1, 4)], 27.6, 1.2, 1.8)
    spot('Holes 24', 'Holes 24', (22.6, 4, 0, 32.6, 30.0, 1.8), 1.0)    # the label points at the upper ring in the middle
    return p.done()


def iris_comb():
    q = iris_all()
    return comb('Pieces', [(6, q['teeth']), (7, q['socket'])], [(9, q['m3']), (10, q['m2'])], gap=2.2).done()


def iris_strip():
    """the pocket lies on its side here, as in the body. The bar behind its end lies over the gap between two boards, and the strip hangs straight down"""
    q, p = iris_all()['strip'], Plate('Strip 11')
    a = q.at(mid=0, bottom=0).size()
    h, m = a[5], (a[1] + a[4] + BACK) / 2                              # the bar is equally long on both sides of piece and stiff back
    p.ext('xy', rect(a[0] - 2.0, m - 10.6, a[0] + PLATE_T, m + 10.6), 0, h, fx.NEW, name='Bar, it lies on the two boards')
    p.ext('xy', rect(a[0], a[4] - .3, a[3], a[4] + BACK), 0, h, fx.JOIN, name='Stiff back')
    p.add(q)
    p.numbers([('11', (a[0] + PLATE_T + a[3]) / 2 - .6, a[4] + BACK / 2 - .2)], h)
    spot(11, 'Strip 11', a, .3)
    return p.done()


def iris_loose(no):
    """rings and short pins that are put together by hand, each with its number on a tab"""
    name, key = {1: ('Seat 1', 'big'), 2: ('Seat 2', 'small'), 3: ('Neck 3', 'neck'), 4: ('Grooves 4', 'grooves'), 5: ('End 5', 'end'), 8: ('Boss 8', 'm4')}[no]
    return loose(name, str(no), iris_all()[key]).done()


def iris_seat_1():
    return iris_loose(1)


def iris_seat_2():
    return iris_loose(2)


def iris_neck():
    return iris_loose(3)


def iris_grooves():
    return iris_loose(4)


def iris_end():
    return iris_loose(5)


def iris_boss():
    return iris_loose(8)


def iris_sleeve():
    """printed in TPU: the open end of a Finger Sleeve, for the steel core"""
    H = hand('iris')
    D, s = H.D, H.part('parts_drive.finger_sleeve', 'Finger Sleeve')
    w = D.FINGER_R + .5
    p = Plate('Sleeve End')
    p.add(Piece(s, '-z', (D.L - w, D.L + w), (-w, w), (D.ARM_Z[1] - 1, D.ARM_Z[1] + 10.0), what='end of a finger sleeve').at(mid=0, bottom=0))
    return p.done()


UP = {'USB Flap': '-x'}                                                # the flap is a whole part of the hand in its own frame, the others are drawn as they lie on the bed
FLAT = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
LYING = {'USB Flap': ((0.0, 0.0, -1.0), (0.0, 1.0, 0.0), (1.0, 0.0, 0.0))}
# name: function, material, place in the picture (the plate for the printer is packed by the kit)
LIST = {'link': {'Pieces': ('link_comb', 'petcf', (0, 0)), 'Holes 16': ('link_holes', 'petcf', (12, -48)), 'Seat 12': ('link_seat', 'petcf', (90, -62)),
                 'Pin 13': ('link_pin', 'petcf', (90, -2)), 'Strip 3': ('link_strip', 'petcf', (92, -24)), 'Key 1': ('link_key', 'petcf', (68, -34)),
                 'Post 10': ('link_post', 'petcf', (96, -42)), 'Pad End': ('pad_piece', 'tpu', (124, -4)), 'USB Flap': ('usb_flap', 'tpu', (124, -36))},
        'rail': {'Pieces': ('rail_comb', 'petcf', (0, 0)), 'Strip 3': ('rail_strip', 'petcf', (14, -29)), 'Key 1': ('rail_key', 'petcf', (40, -28)),
                 'Spring Plug': ('rail_plug', 'petcf', (62, -33)), 'Pad End': ('pad_piece', 'tpu', (106, 2)), 'USB Flap': ('usb_flap', 'tpu', (106, -28))},
        'iris': {'Holes 24': ('iris_holes', 'petcf', (0, 0)), 'Pieces': ('iris_comb', 'petcf', (76, 14)), 'Strip 11': ('iris_strip', 'petcf', (102, -38)),
                 'Seat 1': ('iris_seat_1', 'petcf', (6, -78)), 'Seat 2': ('iris_seat_2', 'petcf', (42, -72)), 'Neck 3': ('iris_neck', 'petcf', (72, -72)), 'Grooves 4': ('iris_grooves', 'petcf', (102, -72)),
                 'End 5': ('iris_end', 'petcf', (76, -38)), 'Boss 8': ('iris_boss', 'petcf', (142, -38)), 'Sleeve End': ('iris_sleeve', 'tpu', (132, -72))}}


# ================================================================ measuring
def reach(solid, q, d, far=30.0):
    """how far it is from the point q along d to the next wall"""
    a, step = 0.0, 0.05
    f = lambda t: solid.is_inside(Vector(*[q[i] + d[i] * t for i in range(3)]))
    while a < far and not f(a + step):
        a += step
    if a >= far:
        return far
    b = a + step
    for _ in range(12):
        m = (a + b) / 2
        a, b = (a, m) if f(m) else (m, b)
    return a


def bought(which, name):
    """diameter and length of a round bought part, from its STEP file"""
    f = [os.path.join(MECH, d, 'step', name + '.step') for d in (which, 'common')]
    b = import_step(next(q for q in f if os.path.exists(q))).bounding_box().size
    a = sorted((b.X, b.Y, b.Z))
    return (a[1], a[0]) if a[1] - a[0] > a[2] - a[1] else (a[0], a[2])


def bores(H, q):
    """number, name, piece, point in the hole, how far that is behind the mouth, direction into the piece, bought part: diameter, length"""
    D, P, S = H.D, H.P, H.S
    if H.name == 'iris':
        (x, y), (u, v), (a, b), (bx, by) = P.polar(D.R, D.PIVOTS[0]), P.polar(P.SCREW_R, P.SCREW_A[2]), P.polar(*D.MP_EARS[0]), (abs(c) for c in S.BOARD_HOLES[0])
        return [(1, 'bearing 6805 in the crown', q['big'], (x, y, D.TOP_BRG[1] - 3.4), .6, '+z', bought('iris', 'b6805')[0], 4.0), (2, 'bearing 6802 in the body', q['small'], (x, y, D.LOW_BRG[1] - 1.0), .6, '-z', bought('iris', 'b6802')[0], 5.0),
                (7, 'hexagon 10 of a finger core', q['socket'], (D.L, 0, D.CORE_Z + 4.0), .6, '-z', 10.0, 4.6), (8, 'long M4 insert in a boss', q['m4'], (u, v, P.INSERT_Z - .6), .6, '-z', *bought('iris', 'insert_m4_long')),
                (9, 'M3 insert for the motor plate', q['m3'], (a, b, D.MP_TOP + .6), .6, '+z', *bought('iris', 'insert_m3')), (10, 'M2 screw for the board', q['m2'], (bx, P.BOARD_Y + by, S.BOARD_TOP + .6), .6, '+z', 2.0, 5.0)]
    g = S._flap_dir(P.BOARD_Y)
    hook = (4, 'anchor of the USB flap, neck', q['usb'], (S.FOOT_X - S.FLAP['t'] - .3, P.BOARD_Y + S.USB_V + g * S.FLAP['anchor'], S.usb_z()), .3, '-x', 3.0, 3.0)
    ins3 = bought(H.name, 'insert_m3')
    if H.name == 'link':
        b695, b688, d5, d8 = (bought('link', n) for n in ('b695', 'b688', 'dowel_5x36', 'dowel_8x24'))
        x, z = P.SHOULDER[0]
        s, y, zd = P.DOOR_SCREWS[0]
        return [hook, (5, 'bearing 695 in the tip of an arm', q['eye'], (0, -D.TIP_IN - .6, D.R), .6, '-y', *b695),
                (6, 'screw M5 over the slot of the nut', q['m5'], (importlib.import_module('fingers').SX, 0, -.6), .6, '-z', 5.0, 1.2), (7, 'M3 insert in the lug of the door', q['door'], (P.LUG_X[1] - .6, y, zd), .6, '-x', *ins3),
                (9, 'socket for the post', q['socket'], (x, P.POST_Y + 5, z), 5, '-y', 2 * P.POST_R, 5.0), (10, 'M3 insert in the post', q['post'], (x, P.POST_Y + .6, z), .6, '+y', *ins3),
                (11, 'pin 5 in the knuckle', q['pin5'], (D.T_PAD, -D.KN_BED + .6, -D.H_SEAT), .6, '+y', d5[0], 0),
                (12, 'bearing 688', q['seat'], (D.B[0], P.CF + .6, D.B[1]), .6, '+y', *b688), (13, 'pin 8', q['pin8'], (0, D.ARM_B + .7, 0), .7, '+y', d8[0], 0)]
    a, d3 = sorted(P.RAIL_X, key=abs)[0], bought('rail', 'dowel_3x12')
    x, y = P.MP_IN[0][0]
    return [hook, (5, 'M3 insert behind the smooth front', q['rail'], (a, P.RAIL_Y + 1, P.RAIL_Z), 1, '+y', *ins3), (7, 'dowel 3', q['dowel'], (P.PINS[0][0], .6, P.PINS[0][1]), .6, '+y', d3[0], d3[1] / 2),
            (8, 'M3 insert in a column', q['column'], (P.COLS[1][0], .6, P.COLS[1][1]), .6, '+y', *ins3), (9, 'M3 insert in the nose', q['nose'], (D.NOSE_SCREW[0], D.NOSE['y'][1] - .6, D.NOSE_SCREW[1][1]), .6, '-y', *ins3),
            (10, 'M2 screw for the board', q['m2'], (abs(S.BOARD_HOLES[0][0]), P.BOARD_Y - abs(S.BOARD_HOLES[0][1]), S.BOARD_TOP + .6), .6, '+z', 2.0, 5.0),
            (6, 'M3 screw below the nut slot', q['nut'], (x, y, P.FLOOR_Z + .6), .6, '+z', 3.0, 3.0)]


def main(which):
    H = hand(which)
    q = globals()[which + '_all']()
    bad = 0
    print(f'{"no.":>4} {"fit":36} {"hole, two ways":>16} {"part":>6} {"depth":>6} {"needs":>6} {"behind":>7}')
    for no, name, piece, pt, off, into, d, length in sorted(bores(H, q), key=lambda k: k[0]):
        s, w = piece.shape.solids()[0], vec(into)
        k = max(range(3), key=lambda i: abs(w[i]))
        u, v = [tuple(float(i == j) for i in range(3)) for j in range(3) if j != k]
        neg = lambda a: tuple(-c for c in a)
        a, b = (2 * min(reach(s, pt, e), reach(s, pt, neg(e))) for e in (u, v))          # a slice may cut one side open
        deep = reach(s, pt, w)
        end = [pt[i] + w[i] * (deep + .01) for i in range(3)]
        t = 0.0
        while deep < 29 and t < 20 and s.is_inside(Vector(*[end[i] + w[i] * t for i in range(3)])):
            t += .02
        full = deep + off
        note = '' if deep >= 29 or full + .02 >= length else '  TOO SHORT'
        bad += bool(note)
        print(f'{no:4d} {name:36} {a:8.2f} {b:7.2f} {d:6.2f} {"open" if deep >= 29 else format(full, ".2f"):>6} {length:6.2f} {"" if deep >= 29 else format(t, ".2f"):>7}{note}')
    return bad


# ================================================================ the picture with the labels
VIEW = (-.10, -1.0, 1.35)                                              # the camera looks from here
# number: text, place of the label from its piece in thousandths of the picture width. Pieces without a number: name of the body
LABEL = {'link': {'5': ('5  bearing 695\n(from behind)', -60, -95), '6': ('6  slot for the\nM5 nut', -20, -100), '7': ('7  M3 insert\n(from behind)', 5, -60), '8': ('8  key slot', 60, -120),
                  '4': ('4  USB flap\n(from behind)', 60, -60), '9': ('9  socket for\nthe post', -40, 105), '11': ('11  pin 5', 5, 75), '2': ('2  pad groove', 35, 105), '0': ('row for pin 8', 45, 70),
                  '13': ('13  pin 8, glue test', 10, -95), '3': ('3  Foot Strip,\nglue test', 70, -60), '1': ('1  finger key', -10, 75), '10': ('10  post with\nM3 insert', 80, 30),
                  '12': ('12  bearing 688, glue test', 0, 110), 'Holes 16': ('rings for bearing 688', -60, 110), 'Pad End': ('end of the soft pad', 0, -75), 'USB Flap': ('USB Flap', 0, 115)},
         'rail': {'5': ('5  rail groove,\ntwo M3 inserts', -20, -95), '6': ('6  nut slot', -25, -110), '7': ('7  dowel 3', 0, -70), '8': ('8  M3 insert', -5, -110), '9': ('9  M3 insert\n(from behind)', 5, -65),
                  '4': ('4  USB flap\n(from behind)', 55, -100), '10': ('10  M2 screw\n(from behind)', 110, -70), '2': ('2  pad groove', -35, 80), '0': ('row for the 3 mm dowel', 0, 75),
                  '3': ('3  Foot Strip,\nglue test', -60, 100), '1': ('1  finger key', 0, 90), 'Spring Plug': ('Spring Plug', 20, 85), 'Pad End': ('end of the soft pad', 110, -80), 'USB Flap': ('USB Flap', 0, 115)},
         'iris': {'Holes 24': ('rings for bearing 6802', 0, -45), '6': ('6  five teeth', -30, -80), '7': ('7  hexagon of a\nfinger (from below)', 20, -85), '10': ('10  M2 screw', 88, 45), '8': ('8  long M4 insert\n(from below)', 10, -80),
                  '9': ('9  M3 insert', 0, 70), '1': ('1  bearing 6805', 0, 100), '2': ('2  bearing 6802\n(from below)', 0, 106), '3': ('3  neck of\nan arm', 0, 105), '4': ('4  grooves for 3\n(from below)', 0, 106),
                  '5': ('5  goes into\na 6802', -100, 10), '11': ('11  Foot Strip,\nglue test', 75, -5), 'Sleeve End': ('end of a\nFinger Sleeve', 20, 90)}}


def picture(which):
    """renders both plates, writes the labels at the places the pieces really have, and draws the glue tests below"""
    import tempfile
    import numpy as np
    from PIL import Image
    import photo
    folder, w, h, m = os.path.join(HERE, which), 1900, 1330, 1.35
    tmp = os.path.join(tempfile.mkdtemp(), 'a.png')
    if photo.main([folder, tmp, ','.join(str(q) for q in VIEW), f'w={w}', f'h={h}', 'zoom=%.4f' % (1.12 / m)]):
        return 1
    A = asm.Asm(folder)
    P = [A.world_mesh(part, f)[0] for _, _, part, f, _ in A.place(0.0)]
    # the same camera as in photo_blender.py
    d = np.array(VIEW) / np.linalg.norm(VIEW)
    x = np.cross((0, 0, 1.0), d)
    x /= np.linalg.norm(x)
    R = np.array([x, np.cross(d, x), d]).T
    lo, hi = np.min([v.min(0) for v in P], 0), np.max([v.max(0) for v in P], 0)
    c = (lo + hi) / 2
    p = (np.vstack([v[::max(1, len(v) // 400)] for v in P]) - c) @ R
    tx = 18 / 85
    ty = tx * h / w
    for _ in range(3):
        dist = max((np.abs(p[:, 0]) * m / tx + p[:, 2]).max(), (np.abs(p[:, 1]) * m / ty + p[:, 2]).max())
        k = dist - p[:, 2]
        s = [(q.max() + q.min()) / 2 * dist for q in (p[:, 0] / k, p[:, 1] / k)]
        p[:, :2] -= s
        c = c + R @ np.array([*s, 0])

    def px(q):
        a = (np.array(q, float) - c) @ R
        return w / 2 * (1 + a[0] / (dist - a[2]) / tx), h / 2 * (1 - a[1] / (dist - a[2]) / ty)

    for f, _, _ in LIST[which].values():                               # fills SPOT
        globals()[f]()
    low = 580
    im = Image.new('RGB', (w, h + low), (236, 237, 241))
    im.paste(Image.open(tmp).convert('RGB'), (0, 0))
    D = Draw(im)
    for no, (text, u, v) in LABEL[which].items():
        body, q = SPOT.get(no) or (no, None)
        at = LIST[which][body][2]
        if q is None:
            b = globals()[LIST[which][body][0]]() if body != 'USB Flap' else None
            b = b and getattr(b, 'shape', b).bounding_box()
            q = ((b.min.X + b.max.X) / 2, b.min.Y + 1.0, b.max.Z) if b else (0, 0, 2.0)
        D.label(text, px((q[0] + at[0], q[1] + at[1], q[2])), u * w / 1000, v * w / 1000)
    D.tests(which, h)
    im.save(os.path.join(HERE, f'coupon_{which}.jpg'), quality=88)
    print('written', f'coupon_{which}.jpg')
    return 0


class Draw:
    """labels and simple side views, all with PIL"""
    INK, RED, WOOD, BLACK, STEEL = (30, 30, 34), (200, 70, 10), (222, 190, 146), (62, 64, 70), (165, 170, 178)

    def __init__(self, im):
        from PIL import ImageDraw, ImageFont
        self.im, self.d, self.F = im, ImageDraw.Draw(im), lambda s, b=True: ImageFont.truetype('arialbd.ttf' if b else 'arial.ttf', s)

    def text(self, x, y, t, size=27, b=True, col=None):
        for k, l in enumerate(t.split('\n')):
            self.d.text((x, y + k * size * 1.25), l, fill=col or self.INK, font=self.F(size, b))

    def label(self, t, q, u, v):
        f, ls = self.F(27), t.split('\n')
        a, b = max(self.d.textlength(l, font=f) for l in ls) / 2 + 12, 16.5 * len(ls) + 6
        x = min(max(q[0] + u, a + 6), self.im.width - a - 6)
        y = max(q[1] + v, b + 6)
        self.d.line((min(max(q[0], x - a), x + a), min(max(q[1], y - b), y + b), *q), fill=self.RED, width=4)
        self.d.ellipse((q[0] - 7, q[1] - 7, q[0] + 7, q[1] + 7), fill=self.RED)
        self.d.rounded_rectangle((x - a, y - b, x + a, y + b), 9, fill=(255, 255, 255), outline=(60, 60, 66), width=2)
        for k, l in enumerate(ls):
            self.d.text((x - self.d.textlength(l, font=f) / 2, y - b + 6 + 33 * k), l, fill=self.INK, font=f)

    def tests(self, which, top):
        s, y0 = 8.0, top + 238                                         # pixels per mm, upper face of the boards
        self.d.rectangle((0, top, self.im.width, self.im.height), fill=(250, 250, 251))
        self.text(40, top + 22, 'Glue tests, seen from the side. One full 10 liter bucket on a cord, that is 10 kg', 30)
        shows = [('pin', 40, 'Pin in 13: lies on its side'), ('strip', 690, 'Foot Strip in 3: turned over'), ('seat', 1300, 'Bearing in 12: turned over')] if which == 'link' else [('strip', 40, 'Foot Strip in 3: turned over')] if which == 'rail' else [('side', 40, 'Foot Strip in 11')]
        for kind, x0, name in shows:
            self.text(x0, top + 76, name, 27)
            c = x0 + 250
            R = lambda a, b, u, v, col: self.d.rectangle((c + a * s, y0 - v * s, c + u * s, y0 - b * s), fill=col, outline=self.INK)
            if kind == 'pin':
                e = 0.0                                                # edge of the board, the pin points to the right
                R(-30, -9, e, 0, self.WOOD)
                R(-8, 0, e, 14.6, self.BLACK), R(-21, 0, -8, 4.2, self.BLACK), R(-11.6, 0, -8, 9, self.BLACK)
                R(-20.4, 4.2, -12.8, 5.2, self.STEEL), R(-19.4, 5.2, -13.8, 7.4, self.STEEL), R(-18.4, -7, -14.8, 4.2, self.STEEL)
                R(-8, 2.6, 16, 10.6, self.STEEL)
                x, y = c + 14 * s, y0 - 10.6 * s
                self.text(c + 17 * s, y0 - 15 * s, '2 mm from\nthe end', 23, False)
                self.text(c - 30 * s, y0 + 11 * s, 'one wood\nscrew 4 mm', 23, False)
            else:
                g = 10.5 if kind == 'seat' else 6.5
                R(-g - 16, -9, -g, 0, self.WOOD), R(g, -9, g + 16, 0, self.WOOD)
                x = c
                if kind == 'strip':
                    R(-10.6, 0, 10.6, 2.2, self.BLACK), R(-5.95, -4.5, 5.95, 0, self.BLACK)
                    R(-4.7, -22.3, 4.7, -1, self.STEEL)
                    self.d.line((c - 4.7 * s, y0 + 4.5 * s, c + 4.7 * s, y0 + 4.5 * s), fill=self.INK, width=3)
                    y = y0 + 10.4 * s
                    self.d.ellipse((c - 2.2 * s, y - 2.2 * s, c + 2.2 * s, y + 2.2 * s), fill=(250, 250, 251), outline=self.INK)
                    self.text(c + (g + 1.5) * s, y0 + 10.5 * s, 'gap 13 mm, cord through\nthe hole of the strip', 23, False)
                elif kind == 'side':
                    R(-10.6, 0, 10.6, 4.2, self.BLACK), R(-4.45, -4.5, 4.45, 0, self.BLACK)
                    R(-4.45, -22.3, -1.45, -1, self.STEEL)
                    x, y = c - 2.95 * s, y0 + 10.4 * s
                    self.text(c + (g + 1.5) * s, y0 + 10.5 * s, 'gap 13 mm, cord through\nthe hole of the strip', 23, False)
                else:
                    R(-14.6, 0, 14.6, 2, self.BLACK), R(-9.65, -4.5, 9.65, 0, self.BLACK)
                    R(-8, -4.5, 8, .5, self.STEEL), R(-4, -4.5, 4, .5, (250, 250, 251)), R(-5, .5, 5, 1.5, self.STEEL)
                    y = y0 - 1.5 * s
                    self.text(c + (g + 1.5) * s, y0 + 10.5 * s, 'gap 21 mm, M5 washer\non the inner ring', 23, False)
            b = self.im.height - 128
            self.d.line((x, y, x, b), fill=self.RED, width=5)
            self.d.polygon(((x - 62, b), (x + 62, b), (x + 48, b + 100), (x - 48, b + 100)), fill=(120, 160, 200), outline=self.INK)
            self.text(x - 38, b + 32, '10 kg', 28)
        if which == 'link':
            self.text(1230, top + 25, 'Black = PET-CF, orange = TPU. Rendered from the CAD files.', 24, False)
        else:
            self.text(760, top + 200, 'Black = PET-CF, orange = TPU.\nRendered from the CAD files.', 26, False)


if __name__ == '__main__':
    a = sys.argv[1:] or ['link']
    sys.exit(picture(a[0]) if 'picture' in a else main(a[0]))
