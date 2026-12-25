"""Camera mount for both grippers. Designed, not built. Text version: CAMERA.md

    from camera import camera_parts
    PARTS, CH, FITS = camera_parts('uvc', grip='link', finger=62)        everything is in group 'body'
kinds    'uvc'     DFRobot FIT0892 and other 38 x 38 or 32 x 32 mm USB camera boards with holes on 28 x 28 mm
         'tripod'  shelf with a 1/4-20 screw: OAK-D, webcams, small cameras
         'strap'   wide shelf, 1/4-20 slot and two hook-and-loop straps: cameras without a thread. Kinect size on a FIXED stand only
         'gopro'   nothing on the slide: a GoPro (two prongs) goes straight into its three prongs
         'gopro2'  adapter with two prongs at both ends, for accessories that have three prongs
options  height = z of the tilt axis (22 to 48), tilt in degrees (0 = looks along +Z, plus = toward the fingertips). Default: AIM below.
         rear_clip = 'right', 'left' or False: side of the cable clip, it sits on the head of the rear M5 screw.

The front M5 screws at x = +/-31 are in here (m5x20 with washer, they also hold the front plate or the cover foot).
The gripper table adds only the two at x = +/-42.

Frames: Camera Bracket and Camera Cable Clip in the world frame. Camera Slide: x and y as in the world, z = 0 at the clamp screw.
Heads: origin on the tilt axis, x along it, z = direction the camera looks, y = away from the gripper.
Print directions (no supports): Bracket and Slide with the rear face on the bed. All heads with the camera side on the bed, prongs up. Clip with its rear face on the bed.
Bought-part models we drew ourselves:  python camera.py steps        Field of view:  python camera.py view [picture.png]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for _d in (HERE, os.path.join(os.path.dirname(HERE), 'cadkit')):
    if _d not in sys.path:
        sys.path.append(_d)
import core_dims as D                                            # noqa: E402
from frames import I, XM, YM, YP, at, frame, mul, rot_x          # noqa: E402

# ---------------------------------------------------------------- shared numbers
Y0 = D.Y_FRONT_OUT                 # 26.5, the bracket sits here
Y_NUT = Y0 + 7.7                   # the washer of the lock nut sits here, inside the mast
Y_FACE = Y_NUT + 3.0               # front face of the mast, the slide sits here
T_SLIDE = 5.0
Y_AX = Y_FACE + T_SLIDE + 10.0     # tilt axis, y = 52.2
LIFT = 15.0                        # tilt axis above the clamp screw
CLAMP = (7.0, 33.0)                # travel of the clamp screw
FEET_X = 31.0
LANE = (52.5, 7.5)                 # x, z of the camera cable beside the robot plate
CABLE = 5.2
CLIP_Y = (D.Y_BASE_REAR - 4.9, D.Y_BASE_REAR - 0.1)         # beside the head of the rear screw
PRONG = dict(t=3.0, gap=3.3, mid=3.1, r=7.5)      # GoPro style, sizes from community libraries (no maker drawing found)
XG = PRONG['mid'] / 2                             # gap of the three prong side: XG to XG + 3.3
X2 = (XG + 0.15, XG + 0.15 + PRONG['t'])          # the two prongs
# FIT0892: board 38 x 38 (maker page), holes 28 x 28 (measured in the maker's photo), depth from the photo and a sister board, +/-3
# off = lens axis from the tilt axis, h = rear face of the board, eye = entrance pupil above the board face
CAM = dict(board=38.0, holes=14.0, t=1.6, lens=20.7, off=19.5, h=15.5, eye=17.0)
# tilt axis height and tilt per gripper and finger length
AIM = {('rail', 62): (22.0, 27.0), ('rail', 80): (22.0, 24.0), ('link', 62): (22.0, 21.0), ('link', 80): (22.0, 19.0)}


def _fx():
    import fx
    return fx


# ---------------------------------------------------------------- parts
def camera_bracket():
    fx = _fx()
    p = fx.Part('Camera Bracket')
    m, zt = 14.8, 43.0
    lx, lz = LANE
    half = [(36.5, 0.5, 3.0), (36.5, 9.4, 1.8), (39.6, 11.6, 1.5), (47.6, 11.6, 0.8), (47.6, 3.4, 1.2), (57.4, 3.4, 1.2), (57.4, 12.6, 3.0), (54.5, 15.2, 3.0), (37.5, 15.2, 4.0),
            (33.5, 11.8, 4.0), (m, 11.8, 6.0), (m, 24.0)]
    p.ext('xz', fx.rounded(half + [(-q[0],) + tuple(q[1:]) for q in half[::-1]]), Y0, Y0 + 5.0, fx.NEW, name='Feet and cable arms')
    p.ext('xz', fx.rounded([(-m, 0.5, 2.0), (m, 0.5, 2.0), (m, zt, 5.0), (-m, zt, 5.0)]), Y0, Y_FACE, fx.JOIN, name='Mast')
    p.chamfer(p.rim('y', Y_FACE), 1.0, 'Mast edges')
    p.ext('xz', [fx.rect(12.2, 2.0, m, zt - 5.0, 1.0), fx.rect(-m, 2.0, -12.2, zt - 5.0, 1.0)], Y_FACE - 0.5, Y_FACE + 3.0, fx.JOIN, name='Guide rails for the slide')
    p.cut('xz', fx.slot(0, CLAMP[0] - 1.0, 0, CLAMP[1] + 1.0, 5.6), Y0 - 1, Y_FACE + 1, name='Height slot')
    p.cut('xz', fx.rounded([(-4.1, -1), (4.1, -1), (4.1, CLAMP[1] + 5.6, 1.0), (-4.1, CLAMP[1] + 5.6, 1.0)]), Y0 - 1, Y_NUT - 1.1, name='Nut channel, open at the bottom')
    p.cut('xz', fx.rounded([(-5.2, -1), (5.2, -1), (5.2, CLAMP[1] + 5.6, 1.0), (-5.2, CLAMP[1] + 5.6, 1.0)]), Y_NUT - 1.2, Y_NUT, name='Washer channel')
    p.cut('xz', [fx.circle(s * FEET_X, D.RP_EDGE_Z, 2.75) for s in (1, -1)], Y0 - 1, Y0 + 6, name='M5 holes')
    p.cut('xz', [fx.circle(s * lx, lz, CABLE / 2) for s in (1, -1)], Y0 - 1, Y0 + 6, name='Cable eyes')
    p.cut('xz', [fx.rounded([(s * (lx - 1.9), lz), (s * (lx + 1.9), lz), (s * (lx + 2.6), 2.0), (s * (lx - 2.6), 2.0)]) for s in (1, -1)], Y0 - 1, Y0 + 6, name='Cable mouths')
    p.cut('xz', [fx.rect(s * 21.0 - 1.0, 3.0, s * 21.0 + 1.0, 8.5, 0.6) for s in (1, -1)], Y0 - 1, Y0 + 6, name='Cable tie slots')
    p.chamfer(p.rim('y', Y0), 0.4, 'Bed edges', must=False)
    return p.done()


def camera_slide():
    """three GoPro style prongs on a plate. x = 0 middle, head of the tilt screw at +x, nut at -x"""
    fx = _fx()
    p = fx.Part('Camera Slide')
    a, y1, w, r = Y_FACE, Y_FACE + T_SLIDE, 12.0, PRONG['r']
    p.ext('xz', fx.rounded([(-w, -7.0, 4.0), (w, -7.0, 4.0), (w, LIFT + 7.0, 4.0), (-w, LIFT + 7.0, 4.0)]), a, y1, fx.NEW, name='Plate')
    eye = fx.hull([(Y_AX, LIFT, r), (y1 - 1, LIFT - 7.5, 0), (y1 - 1, LIFT + 7.0, 0)])
    x3, x4 = XG + PRONG['gap'], XG + PRONG['gap'] + PRONG['t']
    for x0, x1, n in ((-XG, XG, 'Middle prong'), (x3, x4, 'Prong at the screw head'), (-x3 - 2.0, -x3, 'Prong at the nut')):
        p.ext('yz', eye, x0, x1, fx.JOIN, name=n)
    p.ext('yz', fx.hull([(Y_AX, LIFT, 6.6), (y1 - 1, LIFT - 6.6, 0), (y1 - 1, LIFT + 6.6, 0)]), -x3 - 6.6, -x3 - 1.5, fx.JOIN, name='Nut holder')
    p.cut('yz', fx.circle(Y_AX, LIFT, 2.75), -20, 20, name='Tilt axis')
    p.cut('yz', fx.hexagon(Y_AX, LIFT, 8.15, 0), -20, -x3 - 2.0, name='Nut pocket')
    p.cut('xz', fx.circle(0, 0, 2.75), a - 1, y1 + 1, name='Clamp screw')
    p.chamfer(p.rim('y', a), 0.4, 'Bed edges', must=False)
    return p.done()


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


def cable_clip():
    """TPU clip, pushed on the head of the rear M5 screw at x = 42 (head 8.5 mm, 5 high). The hex stays free. Turn it round for the left side.
    It must stay below z = 10.5: the Rail cover and the electronics box start there"""
    fx = _fx()
    p = fx.Part('Camera Cable Clip')
    cx, cz, lx, lz, a, b = D.RP_EDGE_X[1], D.RP_EDGE_Z, LANE[0], 5.4, *CLIP_Y
    p.ext('xz', fx.rounded([(cx - 5.9, 0.4, 3.0), (lx + 4.9, 0.4, 2.0), (lx + 4.9, 10.4, 2.0), (cx - 5.9, 10.4, 3.0)]), a, b, fx.NEW, name='Clip')
    p.cut('xz', fx.circle(cx, cz, 4.25 - 0.15), a - 1, b + 1, name='Seat for the screw head, 0.15 tight')
    p.cut('xz', fx.rounded([(cx - 1.8, -1), (cx + 1.8, -1), (cx + 1.2, 2.0), (cx - 1.2, 2.0)]), a - 1, b + 1, name='Slit, so it can open')
    p.cut('xz', fx.circle(lx, lz, CABLE / 2), a - 1, b + 1, name='Cable eye')
    p.cut('xz', fx.rounded([(lx, lz - 1.9), (lx + 8, lz - 3.2), (lx + 8, lz + 3.2), (lx, lz + 1.9)]), a - 1, b + 1, name='Cable mouth')
    return p.done()


# ---------------------------------------------------------------- table
HEAD = {'uvc': ('USB Camera Holder', 'camera.uvc_holder'), 'tripod': ('Tripod Shelf', 'camera.tripod_shelf'), 'strap': ('Strap Shelf', 'camera.strap_shelf'), 'gopro': None,
        'gopro2': ('Prong Adapter', 'camera.prong_adapter')}


def head_frame(height, tilt):
    """frame of the head on the tilt axis. + tilt turns the view from +Z toward the gripper (-Y)"""
    return rot_x(tilt, (0.0, Y_AX, float(height)))


def camera_parts(kind='uvc', grip='rail', finger=62, height=None, tilt=None, rear_clip='right', step=30):
    """(PARTS, CH, FITS) of the camera mount"""
    if kind not in HEAD:
        raise ValueError(f'no camera head {kind}, there are {sorted(HEAD)}')
    h0, t0 = AIM[(grip, int(finger))]
    height = h0 if height is None else float(height)
    tilt = (min(t0, 20.0) if kind == 'gopro2' else t0) if tilt is None else float(tilt)          # the long adapter reaches the mast above 20
    zc = height - LIFT
    if not CLAMP[0] - 1e-6 <= zc <= CLAMP[1] + 1e-6:
        raise ValueError(f'height must be {CLAMP[0] + LIFT} to {CLAMP[1] + LIFT}')

    def B(f, mat='steel', **k):
        return {**dict(step=f + '.step', kind='bought', mat=mat, bom=f), **k}
    PARTS = {'Camera Bracket': dict(make='camera.camera_bracket', kind='printed', mat='petcf'), 'Camera Slide': dict(make='camera.camera_slide', kind='printed', mat='petcf'),
             'm5x20_cap': B('m5x20_cap'), 'm5x16_cap': B('m5x16_cap'), 'm5_washer': B('m5_washer'), 'm5_nyloc': B('m5_nyloc')}
    g = 'body'
    CH = [(g, 'Camera Bracket', I, step)]
    for s in (1, -1):
        CH += [(g, 'm5_washer', frame((s * FEET_X, Y0 + 5.0, D.RP_EDGE_Z), YP), step), (g, 'm5x20_cap', frame((s * FEET_X, Y0 + 6.0, D.RP_EDGE_Z), YM), step)]
    y1 = Y_FACE + T_SLIDE
    CH += [(g, 'Camera Slide', at(0, 0, zc), step + 1), (g, 'm5_washer', frame((0, Y_NUT, zc), YM), step), (g, 'm5_nyloc', frame((0, Y_NUT - 1.0, zc), YM, (0, 0, 1)), step), (g, 'm5_washer', frame((0, y1, zc), YP), step + 1),
           (g, 'm5x16_cap', frame((0, y1 + 1.0, zc), YM), step + 1)]
    x3 = XG + PRONG['gap']
    CH += [(g, 'm5x20_cap', frame((x3 + PRONG['t'], Y_AX, height), XM), step + 2), (g, 'm5_nyloc', frame((-x3 - 2.0, Y_AX, height), XM, (0, 1, 0)), step + 2)]
    H = head_frame(height, tilt)
    if HEAD[kind]:
        PARTS[HEAD[kind][0]] = dict(make=HEAD[kind][1], kind='printed', mat='petcf')
        CH += [(g, HEAD[kind][0], H, step + 2)]
    if kind == 'uvc':
        PARTS['cam_fit0892'] = B('cam_fit0892', 'pcb', g=30, bom='DFRobot FIT0892', col=(.10, .11, .12))
        PARTS['m2x6_plastic'] = B('m2x6_plastic', 'stainless', bom='M2 x 6 thread forming, McMaster 99461A915')
        c, h, q = CAM['off'], CAM['h'], CAM['holes']
        CH += [(g, 'cam_fit0892', mul(H, at(0, c, h)), step + 3)]
        CH += [(g, 'm2x6_plastic', mul(H, frame((sx * q, c + sy * q, h + CAM['t']), (0, 0, -1))), step + 3) for sx in (1, -1) for sy in (1, -1)]
    if kind in ('tripod', 'strap'):
        PARTS['unc14x38_cap'] = B('unc14x38_cap', bom='1/4-20 x 3/8 in, McMaster 91864A730')
        CH += [(g, 'unc14x38_cap', mul(H, frame((0, SHELF_Y, SHELF_Z), YP)), step + 3)]
    if rear_clip:
        PARTS['Camera Cable Clip'] = dict(make='camera.cable_clip', kind='printed', mat='tpu')
        CH += [(g, 'Camera Cable Clip', I if rear_clip == 'right' else ((0.0, sum(CLIP_Y), 0.0), (-1.0, 0.0, 0.0), (0.0, -1.0, 0.0), (0.0, 0.0, 1.0)), step + 4)]
    FITS = [('m5x20_cap', 'm5_nyloc', 'thread'), ('m5x16_cap', 'm5_nyloc', 'thread'), ('m5x20_cap', 'm5_washer', 'fit'), ('m5x16_cap', 'm5_washer', 'fit'),
            ('m2x6_plastic', 'USB Camera Holder', 'thread formed in the plastic'), ('Camera Cable Clip', 'm5x20_cap', 'soft clip, 0.15 mm tight on the screw head'), ('m5x20_cap', 'Robot Plate', 'M5 thread')]
    return PARTS, CH, FITS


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
# front top edge of the gripper body (y, z), it can hide the lower part of the fingers. Rail: rail/params.py. Link: concept layout A3
EDGE = {'rail': (21.5, 96.5), 'link': (26.5, 121.0)}
WIDE = {'rail': 140.0, 'link': 140.0}


def eye(height, tilt):
    """place of the lens eye and its frame"""
    return mul(head_frame(height, tilt), at(0, CAM['off'], CAM['h'] + CAM['t'] + CAM['eye']))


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


def tip_z(grip, finger, o):
    """height of the fingertip at opening o"""
    if grip == 'rail':
        return 105.5 + finger
    return 51.0 + 84.0 * math.cos(math.asin((o / 2 + 23.0 - 42.0) / 84.0)) + 19.0 + finger


def view(grip, finger, height=None, tilt=None):
    """numbers of one set-up: distance, picture position of the tips, how much of the pads is visible"""
    h0, t0 = AIM[(grip, finger)]
    E = eye(h0 if height is None else height, t0 if tilt is None else tilt)
    o, z = E[0], E[3]
    out = dict(eye=tuple(round(q, 1) for q in o), rows=[])
    ey, ez = EDGE[grip]
    for w in (0.0, 70.0, WIDE[grip]):
        zt = tip_z(grip, finger, w)
        tips = [(s * w / 2, y, zt) for s in (1, -1) for y in (13.5, -13.5)]
        px = [pixel(E, q) for q in tips]
        # line from the eye over the body edge: lowest visible height on the pad (middle line y = 0)
        low = ez + (ey - 0.0) * (ez - o[2]) / (o[1] - ey)
        if grip == 'link' and w / 2 * (o[1] - ey) / o[1] > 24.0:           # the high part of the Link body is only 48 wide
            low = 0.0
        out['rows'].append(dict(opening=w, dist=round(math.dist(o, (0, 0, zt)), 0), seen=all(map(inside, px)), side=round(max(abs(q[0]) for q in px)), up=(round(min(q[1] for q in px)), round(max(q[1] for q in px))),
                                hidden=round(max(0.0, low - (zt - finger)), 1)))
    out['axis_at_tip'] = round(o[1] + z[1] / z[2] * (tip_z(grip, finger, 70) - o[2]), 1)          # y where the lens axis meets the fingertip height
    return out


def sketch(path):
    """side view and calculated picture for both grippers with 62 mm fingers"""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    half = SENSOR[1] / 2 * SENSOR[2] / math.hypot(SENSOR[0], SENSOR[1])
    fig, ax = plt.subplots(2, 2, figsize=(13, 10.5), gridspec_kw=dict(width_ratios=(1, 1.25)))
    grey, org, blue = '#8d9299', '#d9691e', '#2f6fb0'
    for i, (grip, title) in enumerate((('rail', 'Rail gripper'), ('link', 'Link gripper'))):
        E = eye(*AIM[(grip, 62)])
        o, a = E[0], ax[i][0]
        ey, ez = EDGE[grip]
        a.add_patch(Rectangle((-27.5, 1), ey + 27.5, ez - 1, fc='#d8dbdf', ec=grey))
        a.text(-2, 45, 'gripper', ha='center', color='#555')
        for w, al in ((0, 1.0), (WIDE[grip], .35)):
            zt = tip_z(grip, 62, w)
            a.add_patch(Rectangle((-13.5, zt - 62), 27, 62, fc=org, ec='none', alpha=al))
            if grip == 'link' and w:
                a.text(-16, zt - 31, 'open', ha='right', color=org)
        a.text(-16, tip_z(grip, 62, 0) - 5, 'closed' if grip == 'link' else 'finger', ha='right', color=org)
        for d, st in ((0, '-.'), (half, '-'), (-half, '-')):
            t = math.radians(AIM[(grip, 62)][1] + d)
            a.plot([o[1], o[1] - 260 * math.sin(t)], [o[2], o[2] + 260 * math.cos(t)], st, color=blue, lw=1.1)
        b = CAM['board'] / 2
        q = [(-b, -CAM['eye'] - 1.6), (b, -CAM['eye'] - 1.6), (b, -CAM['eye']), (7.3, -CAM['eye']), (7.3, 3.7), (-7.3, 3.7), (-7.3, -CAM['eye']), (-b, -CAM['eye'])]
        a.fill([o[1] + u * E[2][1] + v * E[3][1] for u, v in q], [o[2] + u * E[2][2] + v * E[3][2] for u, v in q], color='#222')
        a.set_xlim(-75, 125); a.set_ylim(0, 245); a.set_aspect('equal')
        a.set_title(f'{title}: from the side, tilt {AIM[(grip, 62)][1]:.0f} degrees'); a.set_xlabel('y in mm (away from the gripper)'); a.set_ylabel('z in mm (0 = flange)')
        a = ax[i][1]
        a.add_patch(Rectangle((-640, -360), 1280, 720, fc='#f4f7fa', ec='#222'))
        body = [pixel(E, (x, ey, ez)) for x in range(-90 if grip == 'rail' else -24, (90 if grip == 'rail' else 24) + 1, 6)]
        a.fill([q[0] for q in body] + [body[-1][0], body[0][0]], [q[1] for q in body] + [-420, -420], color='#d8dbdf', zorder=3)
        for w, al in ((0, 1.0), (70, .7), (WIDE[grip], .4)):
            zt = tip_z(grip, 62, w)
            for s in (1, -1):
                line = [(s * w / 2, y, zt) for y in (-13.5, 13.5)] + [(s * w / 2, 13.5, zt - 62)] + [(s * (w / 2 + 30), 13.5, zt - 62), (s * (w / 2 + 8), 13.5, zt), (s * (w / 2 + 8), -13.5, zt)]
                q = [pixel(E, p) for p in line]
                a.fill([u[0] for u in q], [u[1] for u in q], fc=org, ec='#7a3510', alpha=al, lw=.8, zorder=2)
            t = pixel(E, (w / 2, 0, zt))
            a.text(t[0] + 8, t[1] + 62, f'{w:.0f}', color='#7a3510', ha='center', fontsize=9, zorder=4)
        for p in a.patches[1:]:
            p.set_clip_path(a.patches[0])
        a.plot(0, 0, '+', zorder=4, color=blue, ms=14)
        a.set_xlim(-700, 700); a.set_ylim(-420, 420); a.set_aspect('equal')
        a.set_title('What the camera sees (calculated), fingers open 0, 70 and ' + f'{WIDE[grip]:.0f} mm'); a.set_xlabel('pixels'); a.set_yticks([])
    fig.suptitle('FIT0892 camera with 62 mm fingers. Lens angle 140 degrees read as the picture diagonal, not confirmed by the maker', fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    print(path)


if __name__ == '__main__':
    if sys.argv[1:2] == ['steps']:
        make_steps()
    elif sys.argv[1:2] == ['view']:
        for k in AIM:
            v = view(*k)
            print(k, 'height, tilt', AIM[k], 'eye', v['eye'], 'lens axis at tip height: y', v['axis_at_tip'])
            for q in v['rows']:
                print('   ', q)
        if len(sys.argv) > 2:
            sketch(sys.argv[2])
    else:
        print(__doc__)
