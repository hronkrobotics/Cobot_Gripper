"""Camera bracket of OLGA Rail and OLGA Link: one U that goes round the front of the foot. Designed, not built. Text: OLGA_SHARED.md

    from olga_camera import olga_camera_parts
    PARTS, CH, FITS = olga_camera_parts('uvc', grip='link', finger=62)         everything in group 'body'
    and in the same table  olga_shared.shared(..., camera=True)                the four side screws become M4 x 16 and hold the bracket too
kinds    'uvc'     DFRobot FIT0892 and other 38 x 38 or 32 x 32 mm USB camera boards with holes on 28 x 28 mm
         'tripod'  shelf with a 1/4-20 screw: OAK-D, webcams, small cameras
         'strap'   wide shelf with two hook-and-loop straps: cameras without a thread
         'gopro'   nothing on the slide: a GoPro (two prongs) goes straight into its three prongs
         'gopro2'  adapter with two prongs at both ends, for accessories that have three prongs
options  height = z of the tilt axis (22 to 48), tilt in degrees (0 = looks along +Z, plus = toward the fingertips). Default: AIM below.

The heads are the parts of camera.py, unchanged. New are the Camera Slide (only its nut pocket) and the Camera Bracket: legs 4 thick beside the foot, below the USB flap,
with a cone round every screw that sits in the countersink of the body, so the four screws hold the gripper as well as before.
Print: bracket with its lower edge (z = 0.4) on the bed, no supports. Field of view:  python olga_camera.py view link|rail [folder of a table]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for _d in (HERE, os.path.join(os.path.dirname(HERE), 'cadkit')):
    if _d not in sys.path:
        sys.path.append(_d)
import camera as C                                               # noqa: E402
import olga_shared as S                                          # noqa: E402
from frames import I, XM, YM, YP, at, frame, mul, rot_x          # noqa: E402

LEG = dict(x0=S.FOOT_X + 0.15, x1=S.FOOT_X + 4.0, z0=0.4, z1=9.7, rear=-18.0)
Y0 = 36.4                          # inside face of the front bar. The bodies are 36.0 deep or less
SHIFT = Y0 - C.Y0                  # the parts of camera.py stand this much further out
Y_NUT, Y_FACE, Y_AX = C.Y_NUT + SHIFT, C.Y_FACE + SHIFT, C.Y_AX + SHIFT
AIM = {('link', 62): (24.0, 24.0), ('link', 80): (24.0, 22.0), ('rail', 62): (24.0, 30.0), ('rail', 80): (24.0, 28.0)}


def camera_bracket():
    import fx
    p = fx.Part('Camera Bracket')
    x0, x1, z0, z1, yr = LEG['x0'], LEG['x1'], LEG['z0'], LEG['z1'], LEG['rear']
    m, zt, bar, hi = 14.8, 43.0, 6.0, 15.0
    out, inn = 10.0, 5.0
    half = [(x1, yr, 1.9), (x1, Y0 + bar, out), (m + 8, Y0 + bar, 7.0), (m, Y_FACE, 1.0)]
    plan = half + [(-q[0], *q[1:]) for q in half[::-1]] + [(-x0, yr, 1.9), (-x0, Y0, inn), (x0, Y0, inn), (x0, yr, 1.9)]
    p.ext('xy', fx.rounded(plan), z0, zt, fx.NEW, name='U round the foot')
    # side view: low beside the USB flap, higher at the front
    p.ext('yz', fx.rounded([(yr - 1, z0 - 1), (70, z0 - 1), (70, zt + 1), (30.0, zt + 1), (30.0, hi), (23.0, hi, 6.0), (14.8, z1, 6.0), (yr - 1, z1)]), -60, 60, fx.COMMON, name='Low under the USB flap')
    p.ext('xz', fx.rounded([(-60, z0 - 1), (60, z0 - 1), (60, hi), (m + 5.0, hi, 16.0), (m, zt, 8.0), (-m, zt, 8.0), (-m - 5.0, hi, 16.0), (-60, hi)]), -60, 90, fx.COMMON, name='Mast flows into the U')
    p.ext('xz', [fx.rect(12.2, z0, 14.4, zt - 9.0), fx.rect(-14.4, z0, -12.2, zt - 9.0)], Y_FACE - 0.5, Y_FACE + 3.0, fx.JOIN, name='Guide rails for the slide')
    a, b = C.CLAMP
    p.cut('xz', fx.slot(0, a - 1.0, 0, b + 1.0, 5.6), Y0 - 1, Y_FACE + 1, name='Height slot')
    p.cut('xz', fx.rounded([(-4.1, -1), (4.1, -1), (4.1, b + 5.6, 1.0), (-4.1, b + 5.6, 1.0)]), Y0 - 1, Y_NUT - 1.1, name='Nut channel, open at the bottom')
    p.cut('xz', fx.rounded([(-5.2, -1), (5.2, -1), (5.2, b + 5.6, 1.0), (-5.2, b + 5.6, 1.0)]), Y_NUT - 1.2, Y_NUT, name='Washer channel')
    z = S.SIDE_Z + S.SIDE_UP
    for s in (1, -1):
        for y in S.SIDE_Y:
            r = S.SIDE_HEAD / 2 - 0.1                            # 0.1 inside the countersink of the body, so the cone touches before the leg does
            p.spin(fx.rounded([(0, 0), (r + .3, 0), (r + .3, x0 - S.FOOT_X + .05), (r, x0 - S.FOOT_X + .15), (r - 1.45, x0 - S.FOOT_X + 1.6), (0, x0 - S.FOOT_X + 1.6)]), (s * (x0 + .15), y, z), '-x' if s > 0 else '+x', fx.JOIN, 'Cone in the countersink')
        p.hole([(s * x1, y, z) for y in S.SIDE_Y], '-x' if s > 0 else '+x', S.SIDE_D + .2, 7.0, head=8.4, sink=0.1, name='M4 countersunk, ' + ('right' if s > 0 else 'left'))
        for y in (0.0, 25.0):                                    # a tie goes round the leg and holds the camera cable
            p.cut('xy', fx.rect(min(s * (x0 - 1), s * (x0 + 1.2)), y - 1.8, max(s * (x0 - 1), s * (x0 + 1.2)), y + 1.8), z0 - 1, hi + 1, name='Room for a cable tie')
    return p.done()


def camera_slide():
    """the slide of camera.py, on the new mast, nut pocket with a corner up, so it needs no support. Rear face on the bed"""
    import fx
    p = fx.Part('Camera Slide')
    a, y1, w, r = Y_FACE, Y_FACE + C.T_SLIDE, 12.0, C.PRONG['r']
    p.ext('xz', fx.rounded([(-w, -7.0, 4.0), (w, -7.0, 4.0), (w, C.LIFT + 7.0, 4.0), (-w, C.LIFT + 7.0, 4.0)]), a, y1, fx.NEW, name='Plate')
    eye_ = fx.hull([(Y_AX, C.LIFT, r), (y1 - 1, C.LIFT - 7.5, 0), (y1 - 1, C.LIFT + 7.0, 0)])
    x3, x4 = C.XG + C.PRONG['gap'], C.XG + C.PRONG['gap'] + C.PRONG['t']
    for x0, x1, n in ((-C.XG, C.XG, 'Middle prong'), (x3, x4, 'Prong at the screw head'), (-x3 - 2.0, -x3, 'Prong at the nut')):
        p.ext('yz', eye_, x0, x1, fx.JOIN, name=n)
    p.ext('yz', fx.hull([(Y_AX, C.LIFT, 6.6), (y1 - 1, C.LIFT - 6.6, 0), (y1 - 1, C.LIFT + 6.6, 0)]), -x3 - 6.6, -x3 - 1.5, fx.JOIN, name='Nut holder')
    p.cut('yz', fx.circle(Y_AX, C.LIFT, 2.75), -20, 20, name='Tilt axis')
    p.cut('yz', fx.hexagon(Y_AX, C.LIFT, 8.15, 30), -20, -x3 - 2.0, name='Nut pocket')
    p.cut('xz', fx.circle(0, 0, 2.75), a - 1, y1 + 1, name='Clamp screw')
    p.chamfer(p.rim('y', a), 0.4, 'Bed edges', must=False)
    return p.done()


def head_frame(height, tilt):
    """frame of the head on the tilt axis. + tilt turns the view from +Z toward the gripper (-Y)"""
    return rot_x(tilt, (0.0, Y_AX, float(height)))


def olga_camera_parts(kind='uvc', grip='link', finger=62, height=None, tilt=None, step=40):
    """(PARTS, CH, FITS) of the camera mount. Use it together with olga_shared.shared(..., camera=True)"""
    if kind not in C.HEAD:
        raise ValueError(f'no camera head {kind}, there are {sorted(C.HEAD)}')
    h0, t0 = AIM[(grip, int(finger))]
    height = h0 if height is None else float(height)
    tilt = (min(t0, 20.0) if kind == 'gopro2' else t0) if tilt is None else float(tilt)
    zc = height - C.LIFT
    if not C.CLAMP[0] - 1e-6 <= zc <= C.CLAMP[1] + 1e-6:
        raise ValueError(f'height must be {C.CLAMP[0] + C.LIFT} to {C.CLAMP[1] + C.LIFT}')
    black, steel = (.12, .12, .13), (.62, .64, .67)
    B = S.buy
    PARTS = {'Camera Bracket': dict(make='olga_camera.camera_bracket', kind='printed', mat='petcf', bom='printed', up='z', load='y'),
             'Camera Slide': dict(make='olga_camera.camera_slide', kind='printed', mat='petcf', bom='printed', up='y'),
             'm5x20_cap': B('m5x20_cap', bom='McMaster 91290A242', col=black), 'm5x16_cap': B('m5x16_cap', bom='McMaster 91290A232', col=black),
             'm5_washer': B('m5_washer', bom='DigiKey H769-ND', col=steel), 'm5_nyloc': B('m5_nyloc', bom='McMaster 90576A104', col=steel)}
    g, x3 = 'body', C.XG + C.PRONG['gap']
    y1 = Y_FACE + C.T_SLIDE
    CH = [(g, 'Camera Bracket', I, step),
          (g, 'm5_washer', frame((0, Y_NUT, zc), YM), step), (g, 'm5_nyloc', frame((0, Y_NUT - 1.0, zc), YM, (0, 0, 1)), step),
          (g, 'Camera Slide', at(0, 0, zc), step + 1), (g, 'm5_washer', frame((0, y1, zc), YP), step + 1), (g, 'm5x16_cap', frame((0, y1 + 1.0, zc), YM), step + 1),
          (g, 'm5x20_cap', frame((x3 + C.PRONG['t'], Y_AX, height), XM), step + 2), (g, 'm5_nyloc', frame((-x3 - 2.0, Y_AX, height), XM, (0, 0, 1)), step + 2)]
    H = head_frame(height, tilt)
    if C.HEAD[kind]:
        PARTS[C.HEAD[kind][0]] = dict(make=C.HEAD[kind][1], kind='printed', mat='petcf', bom='printed', up='-y' if kind in ('tripod', 'strap') else '-z')          # shelves lie on the side where the camera stands
        CH += [(g, C.HEAD[kind][0], H, step + 2)]
    if kind == 'uvc':
        PARTS['cam_fit0892'] = B('cam_fit0892', 'pcb', g=30, bom='DFRobot FIT0892', col=(.10, .11, .12))
        PARTS['m2x6_plastic'] = B('m2x6_plastic', 'stainless', bom='McMaster 99461A915')
        c, h, q = C.CAM['off'], C.CAM['h'], C.CAM['holes']
        CH += [(g, 'cam_fit0892', mul(H, at(0, c, h)), step + 3)]
        CH += [(g, 'm2x6_plastic', mul(H, frame((sx * q, c + sy * q, h + C.CAM['t']), (0, 0, -1))), step + 3) for sx in (1, -1) for sy in (1, -1)]
    if kind in ('tripod', 'strap'):
        PARTS['unc14x38_cap'] = B('unc14x38_cap', bom='McMaster 91864A730')
        CH += [(g, 'unc14x38_cap', mul(H, frame((0, C.SHELF_Y, C.SHELF_Z), YP)), step + 3)]
    FITS = [('m5x20_cap', 'm5_nyloc', 'thread'), ('m5x16_cap', 'm5_nyloc', 'thread'), ('m5x20_cap', 'm5_washer', 'fit'), ('m5x16_cap', 'm5_washer', 'fit'),
            ('m2x6_plastic', 'USB Camera Holder', 'thread formed in the plastic'), ('m4x16_csk', 'Camera Bracket', 'cone seat')]
    return PARTS, CH, FITS


# ---------------------------------------------------------------- what the camera sees
def eye(height, tilt):
    return mul(head_frame(height, tilt), at(0, C.CAM['off'], C.CAM['h'] + C.CAM['t'] + C.CAM['eye']))


def look(name, grip, finger=62, tip=None, openings=None, height=None, tilt=None, quiet=False):
    """name = folder of a gripper table. Rays from the lens to the front edge and the middle of both fingertips at every opening, against the real parts.
    Prints picture places (1280 x 720, fisheye as in camera.py) and what is in the way"""
    import numpy as np
    import trimesh
    from asm import Asm
    A = Asm(name)
    h0, t0 = AIM[(grip, finger)]
    E = eye(h0 if height is None else height, t0 if tilt is None else tilt)
    out = []
    for o in openings or A.T.OPENINGS:
        ms, names, tipz = [], [], 0
        for i, g, part, f, step in A.place(float(o)):
            if 'amera' in part or part.startswith(('cam_', 'm2x6', 'unc', 'm5_', 'm5x20')):
                continue
            v, t = A.world_mesh(part, f)
            if v[:, 1].max() < 0:
                continue
            ms.append(trimesh.Trimesh(v, t, process=False))
            names.append(part)
            tipz = max(tipz, v[:, 2].max())
        for y in (13.5, 0.0):                                    # front edge of the pad, then the middle of its face
            for x in ((o / 2 + 1.0, -o / 2 - 1.0) if y else (o / 2 - .3, .3 - o / 2)):
                if not y and not o:
                    continue
                for dz in (0.0, -20.0):
                    P = np.array((x, y, tipz - 1.5 + dz))
                    d = P - np.array(E[0])
                    L = np.linalg.norm(d)
                    hit = [n for m, n in zip(ms, names) if len(q := m.ray.intersects_location([E[0]], [d / L], multiple_hits=True)[0]) and (np.linalg.norm(q - np.array(E[0]), axis=1) < L - 1.5).any()]
                    px = C.pixel(E, tuple(P))
                    out.append((o, x, y, dz, px, C.inside(px), sorted(set(hit))))
                    if not quiet:
                        print(f'open {o:5.0f}  point ({x:6.1f}, {y:4.1f}, {P[2]:6.1f})  picture ({px[0]:5.0f}, {px[1]:5.0f}) {"in" if out[-1][5] else "OUTSIDE"}  {"free" if not hit else "behind " + ", ".join(sorted(set(hit)))}')
    return E, out


if __name__ == '__main__':
    if sys.argv[1:2] == ['view']:
        E, out = look(sys.argv[3] if len(sys.argv) > 3 else sys.argv[2], sys.argv[2])
        print('lens at', [round(q, 1) for q in E[0]])
    else:
        print(__doc__)
