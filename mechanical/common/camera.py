"""Heads of the camera mount: the parts that hold a camera on the tilt axis. Designed, not built. Text version: CAMERA.md
The bracket, the slide and the table of the mount are in olga_camera.py.

heads    uvc_holder      DFRobot FIT0892 and other 38 x 38 or 32 x 32 mm USB camera boards with holes on 28 x 28 mm
         tripod_shelf    shelf with a 1/4-20 screw: OAK-D, webcams, small cameras
         strap_shelf     wide shelf, 1/4-20 slot and two hook-and-loop straps: cameras without a thread. Kinect size on a FIXED stand only
         prong_adapter   two prongs at both ends, for accessories that have three prongs
         (none)          a GoPro (two prongs) goes straight into the three prongs of the slide

Frame of a head: origin on the tilt axis, x along it, z = direction the camera looks, y = away from the gripper.
Print direction (no supports): camera side on the bed, prongs up.
Bought-part models we drew ourselves:  python camera.py steps
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for _d in (HERE, os.path.join(os.path.dirname(HERE), 'cadkit')):
    if _d not in sys.path:
        sys.path.append(_d)

# ---------------------------------------------------------------- sizes. olga_camera.py moves the y values to the front bar of its bracket
Y0 = 26.5                          # rear face of the mast
Y_NUT = Y0 + 7.7                   # the washer of the lock nut sits here, inside the mast
Y_FACE = Y_NUT + 3.0               # front face of the mast, the slide sits here
T_SLIDE = 5.0
Y_AX = Y_FACE + T_SLIDE + 10.0     # tilt axis, y = 52.2
LIFT = 15.0                        # tilt axis above the clamp screw
CLAMP = (7.0, 33.0)                # travel of the clamp screw
PRONG = dict(t=3.0, gap=3.3, mid=3.1, r=7.5)      # GoPro style, sizes from community libraries (no maker drawing found)
XG = PRONG['mid'] / 2                             # gap of the three prong side: XG to XG + 3.3
X2 = (XG + 0.15, XG + 0.15 + PRONG['t'])          # the two prongs
# FIT0892: board 38 x 38 (maker page), holes 28 x 28 (measured in the maker's photo), depth from the photo and a sister board, +/-3
# off = lens axis from the tilt axis, h = rear face of the board, eye = entrance pupil above the board face
CAM = dict(board=38.0, holes=14.0, t=1.6, lens=20.7, off=19.5, h=15.5, eye=17.0)


def _fx():
    import fx
    return fx


# ---------------------------------------------------------------- parts
def _two(p, fx, up, back, front):
    """two prongs from the tilt axis up to z = up, there from y = -back to front. Slim at the back, so the head can tilt 35 degrees"""
    eye = fx.hull([(0, 0, PRONG['r']), (-back, up, 0), (front, up, 0)])
    for i, (a, b) in enumerate((X2, (-X2[1], -X2[0]))):
        p.ext('yz', eye, a, b, fx.JOIN, name=f'Prong {i + 1}')


def uvc_holder():
    """U-shaped frame. Only its two arms touch the board, where the rear side of the FIT0892 is flat. The plug points away from the gripper"""
    fx = _fx()
    p = fx.Part('USB Camera Holder')
    c, h, q = CAM['off'], CAM['h'], CAM['holes']
    b = CAM['board'] / 2
    out = [(-b, c - 21.5, 4.0), (b, c - 21.5, 4.0), (b, c + 18.0, 3.0), (11.8, c + 18.0, 2.0), (11.8, c - 14.4, 3.0), (-11.8, c - 14.4, 3.0), (-11.8, c + 18.0, 2.0), (-b, c + 18.0, 3.0)]
    p.ext('xy', fx.rounded(out), h - 5.5, h, fx.NEW, name='Frame')
    _two(p, fx, h - 5.0, 0.5, 6.0)
    p.cut('yz', [('M', (c - 23, h - 6.5)), ('L', (c - 18.5, h - 6.5)), ('L', (c - 22.5, h - 2.5)), ('L', (c - 23, h - 2.5))], -b - 1, b + 1, name='Room to tilt')
    p.cut('yz', fx.circle(0, 0, 2.75), -20, 20, name='Tilt axis')
    p.cut('xy', [fx.circle(sx * q, c + sy * q, 0.8) for sx in (1, -1) for sy in (1, -1)], h - 6, h + 1, name='Pilot holes for M2 thread forming screws')
    p.cut('xy', [fx.rect(sx * 15.4 - 2.2, c + 1.0, sx * 15.4 + 2.2, c + 3.0, 0.6) for sx in (1, -1)], h - 7, h + 1, name='Cable tie slots')
    p.chamfer(p.rim('z', h), 0.4, 'Bed edges', must=False)
    return p.done()


SHELF_Y, SHELF_T, SHELF_Z = 8.5, 5.0, 15.0        # rear face and thickness of the shelf, height of the 1/4-20 screw above the tilt axis


def _shelf(name, hx, z0, z1, slot_x, strap=None):
    fx = _fx()
    p = fx.Part(name)
    a, b = SHELF_Y, SHELF_Y + SHELF_T
    p.ext('xz', fx.rounded([(-hx, z0, 5.0), (hx, z0, 5.0), (hx, z1, 5.0), (-hx, z1, 5.0)]), a, b, fx.NEW, name='Shelf')
    eye = fx.hull([(0, 0, PRONG['r']), (a + 0.5, -PRONG['r'], 0), (a + 0.5, PRONG['r'], 0)])
    for i, (u, v) in enumerate((X2, (-X2[1], -X2[0]))):
        p.ext('yz', eye, u, v, fx.JOIN, name=f'Prong {i + 1}')
    if strap:
        p.ext('xz', [fx.rect(u0, z - 1.3, u1, z + 1.3, 0.5) for u0, u1 in ((14.0, hx - 5), (5 - hx, -14.0)) for z in (z0 + 2.4, z1 - 2.4)], a - 5.0, a + 0.5, fx.JOIN, name='Stiffening ribs')
        zm = (z0 + z1) / 2
        p.cut('xz', [fx.rect(sx * strap - 2.2, zm - 11.0, sx * strap + 2.2, zm + 11.0, 1.0) for sx in (1, -1)], a - 1, b + 1, name='Slots for 20 mm straps')
    p.cut('yz', fx.circle(0, 0, 2.75), -10, 10, name='Tilt axis')
    p.cut('xz', fx.slot(-slot_x, SHELF_Z, slot_x, SHELF_Z, 6.8), a - 1, b + 1, name='Slot for the 1/4-20 screw')
    p.chamfer(p.rim('y', b), 0.6, 'Bed edges', must=False)
    return p.done()


def tripod_shelf():
    return _shelf('Tripod Shelf', 22.0, -9.0, 24.0, 14.0)


def strap_shelf():
    return _shelf('Strap Shelf', 65.0, -14.0, 30.0, 32.0, strap=54.0)


def prong_adapter():
    """two prongs down into the slide, two prongs up, turned 90 degrees, so it also gives a pan axis. The upper eyes are cut flat for the bed"""
    fx = _fx()
    p = fx.Part('Prong Adapter')
    H, r = 30.0, PRONG['r']
    p.ext('xy', fx.rect(-7.5, -4.8, 7.5, 4.8, 2.0), 13.0, H - 9.0, fx.NEW, name='Middle')
    _two(p, fx, 13.5, 3.0, 5.2)
    eye = fx.hull([(0, H, r), (-r, H - 9.5, 0), (r, H - 9.5, 0)])
    for i, (u, v) in enumerate((X2, (-X2[1], -X2[0]))):
        p.ext('xz', eye, u, v, fx.JOIN, name=f'Upper prong {i + 1}')
    p.cut('yz', fx.circle(0, 0, 2.75), -20, 20, name='Tilt axis')
    p.cut('xz', fx.circle(0, H, 2.75), -20, 20, name='Pan axis')
    p.cut('xy', fx.rect(-20, -20, 20, 20), H + 6.0, H + 20, name='Flat for the print bed')
    return p.done()


HEAD = {'uvc': ('USB Camera Holder', 'camera.uvc_holder'), 'tripod': ('Tripod Shelf', 'camera.tripod_shelf'), 'strap': ('Strap Shelf', 'camera.strap_shelf'), 'gopro': None,
        'gopro2': ('Prong Adapter', 'camera.prong_adapter')}


# ---------------------------------------------------------------- bought parts, our own simple models
def make_steps():
    """writes cam_fit0892, unc14x38_cap and m2x6_plastic into common/step"""
    from build123d import Align, Box, Color, Compound, Cone, Cylinder, Pos, RegularPolygon, Rot, export_step, extrude
    out = os.path.join(HERE, 'step')
    cc = (Align.CENTER, Align.CENTER, Align.MIN)

    def cy(r, z0, z1, x=0.0, y=0.0):
        return Pos(x, y, z0) * Cylinder(r, z1 - z0, align=cc)

    def bx(x0, y0, z0, x1, y1, z1):
        return Pos((x0 + x1) / 2, (y0 + y1) / 2, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=cc)
    # camera: origin on the rear face of the board, lens axis = +Z, plug side = +Y
    b, top = CAM['board'] / 2, CAM['t'] + CAM['lens']
    pcb = bx(-b, -b, 0, b, b, 1.6)
    for sx in (1, -1):
        for sy in (1, -1):
            pcb -= Pos(sx * 14, sy * 14, 0) * Rot(0, 0, 45 * sx * sy) * (bx(-.5, -1.05, -1, .5, 1.05, 3) + cy(1.05, -1, 3, .5) + cy(1.05, -1, 3, -.5))
            pcb -= cy(0.9, -1, 3, sx * 17.05, sy * 17.05)
        pcb -= bx(sx * 17.0 - .5, -9.5, -1, sx * 17.0 + .5, 9.5, 3)
        pcb -= bx(-9.5, sx * 17.0 - .5, -1, 9.5, sx * 17.0 + .5, 3)
    hold = bx(-7, -7, 1.6, 7, 7, 9.0) + bx(-11.2, -2.1, 1.6, 11.2, 2.1, 4.0) + cy(6.8, 9.0, 12.0)
    lens = cy(7.3, 12.0, top) - Pos(0, 0, top - 1.6) * Cone(4.6, 6.2, 1.7, align=cc)
    glass = cy(4.6, top - 1.6, top - 1.1)
    plug = bx(-5.0, 10.4, -6.4, 5.0, 15.6, 0)
    chips = [bx(-1.9, -9.1, -1.0, 4.5, -4.1, 0), bx(4.8, -13.4, -1.7, 10.0, -6.2, 0)]
    parts = [(pcb, (.04, .05, .06), 'board'), (hold, (.10, .10, .11), 'lens holder'), (lens, (.07, .07, .08), 'lens'), (glass, (.25, .12, .05), 'glass'), (plug, (.92, .92, .88), 'plug')]
    parts += [(q, (.15, .15, .16), 'chip') for q in chips]
    parts += [(Pos(x, 15.6, -4.0) * Rot(-90, 0, 0) * Cylinder(0.65, 7, align=cc), c, 'wire') for x, c in zip((-3, -1, 1, 3), ((.1, .1, .1), (.1, .6, .2), (.9, .9, .9), (.8, .1, .1)))]
    ch = []
    for s, c, n in parts:
        for so in s.solids():
            so.label, so.color = n, Color(*c)
            ch.append(so)
    export_step(Compound(label='cam_fit0892', children=ch), os.path.join(out, 'cam_fit0892.step'))
    # 1/4-20 x 3/8 in socket head screw: head 3/8 x 1/4 in, key 3/16 in (McMaster page). Same frame as the other screws
    s = cy(9.525 / 2, -6.35, 0) + cy(3.175, 0, 9.525)
    s = (s - Pos(0, 0, -6.35) * extrude(RegularPolygon(4.7625 / math.sqrt(3), 6), 3.05)).solids()[0]
    s.label, s.color = 'unc14x38_cap', Color(.13, .13, .14)
    export_step(s, os.path.join(out, 'unc14x38_cap.step'))
    # M2 x 6 pan head screw for plastic: head about 4 x 1.6 (usual size, not from a drawing)
    s = cy(2.0, -1.6, 0) + cy(1.0, 0, 5.2) + Pos(0, 0, 5.2) * Cone(1.0, 0.4, 0.8, align=cc)
    s = (s - Pos(0, 0, -1.6) * (bx(-1.1, -.25, 0, 1.1, .25, .9) + bx(-.25, -1.1, 0, .25, 1.1, .9))).solids()[0]
    s.label, s.color = 'm2x6_plastic', Color(.68, .69, .71)
    export_step(s, os.path.join(out, 'm2x6_plastic.step'))
    print('wrote cam_fit0892, unc14x38_cap, m2x6_plastic')


# ---------------------------------------------------------------- field of view
SENSOR = (1280, 720, 140.0)           # FIT0892 picture and lens angle. We read the 140 degrees as the picture diagonal: the maker does not say


def pixel(E, p):
    """picture position of the world point p, seen from the frame E. Equidistant fisheye. (0, 0) = middle, second number up = away from the gripper"""
    o, ex, ey, ez = E
    d = [p[i] - o[i] for i in range(3)]
    x, y, z = (sum(d[i] * q[i] for i in range(3)) for q in (ex, ey, ez))
    w = math.hypot(x, y)
    a = math.degrees(math.atan2(w, z))
    k = a * math.hypot(SENSOR[0], SENSOR[1]) / SENSOR[2]
    return (k * x / w, k * y / w) if w > 1e-9 else (0.0, 0.0)


def inside(q):
    return abs(q[0]) <= SENSOR[0] / 2 and abs(q[1]) <= SENSOR[1] / 2


if __name__ == '__main__':
    if sys.argv[1:2] == ['steps']:
        make_steps()
    else:
        print(__doc__)
