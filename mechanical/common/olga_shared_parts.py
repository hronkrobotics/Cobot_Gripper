"""Own parts that OLGA Rail and OLGA Link share. Numbers and table: olga_shared.py. Designed, not built.

Frames  Robot Plate, Centring Ring, UR Adapter   world frame, z = 0 on the robot flange (the adapter is drawn with z = 0 on the UR20 flange)
        Board              middle of the board, z = 0 on its upper face
        USB Flap           origin on the outside face of the body in the middle of the USB socket, x outward, y toward the anchor
        Cable Grommet      z = 0 on the outside face of the body, z goes into the body
"""
from fx import *
import olga_shared as S


def robot_plate():
    """6061, 8 mm, milled from one side, turned over for the ring recess, two holes in each narrow edge. Tight: dowel hole 6 H7, recess 31.6 +0.1"""
    a, b, t, r = S.PLATE['x'], S.PLATE['y'], S.PLATE['t'], S.PLATE['r']
    p = Part('Robot Plate')
    p.ext('xy', rect(-a, -b, a, b, r), 0, t, NEW, name='Plate')
    p.cut('xy', [circle(x, y, 3.3) for x, y in S.M6], -1, t + 1, name='M6 clearance')
    p.cut('xy', [circle(x, y, 5.5) for x, y in S.M6], S.M6_SEAT, t + 1, name='M6 low heads')
    p.cut('xy', circle(0, 0, 15.8), -1, 3.0, name='Recess for the centring ring')
    p.cut('xy', circle(0, 0, 13.4), 0, t + 1, name='Middle hole')
    p.cut('xy', [rect(-9.5, s * 22 - 4.5, 9.5, s * 22 + 4.5, 3) for s in (1, -1)] + [rect(a * 28.75 - 3.25, b * 21.75 - 4.25, a * 28.75 + 3.25, b * 21.75 + 4.25, 3) for a in (1, -1) for b in (1, -1)]
          + [rect(-32, -6.5, -19.5, 6.5, 3)], 3.0, t + 1, name='Pockets, only to save mass')
    p.cut('xy', circle(S.DOWEL_X, 0, 3.0), -1, t + 1, name='Dowel hole 6 H7')
    for s in (1, -1):
        p.hole([(s * a, y, S.SIDE_Z) for y in S.SIDE_Y], '-x' if s > 0 else '+x', 3.3, 9.5, name='M4 thread, 8 deep')
    p.chamfer(p.rim('z', t), 0.4, 'Upper edge')
    p.chamfer(p.rim('z', 0), 0.4, 'Lower edge')
    return p.done()


def foot_strip():
    """3 mm aluminium, laser cut, countersunk, four equal pieces. Glued flush into the narrow sides of the foot, one round each side screw: it spreads the force of the screw, the plastic alone would be too weak there.
    Own frame: middle of the hole, z = 0 lies against the shell, x along the foot. Any way round"""
    k = S.STRIP
    p = Part('Foot Strip')
    p.ext('xy', rect(-k['l'] / 2, -k['h'] / 2, k['l'] / 2, k['h'] / 2, 0.8), 0, k['t'], NEW, name='Strip')
    p.hole((0, 0, k['t']), '-z', S.SIDE_D, 5.0, head=S.SIDE_HEAD, sink=S.SCREW_SINK, name='M4 countersunk')
    return p.done()


def ur_adapter():
    """6061, 12 mm, turned and milled, for ISO 9409-1-80-6-M8 (UR20, UR30). z = 0 on the robot flange, the robot plate sits on z = 12.
    Tight: dowel hole 6 H7. All sizes with a tolerance stand in olga_shared.DRAW"""
    p = Part('UR Adapter')
    p.ext('xy', circle(0, 0, 50), 0, 12, NEW, name='Disc')
    p.cut('xy', [circle(x, y, 4.5) for x, y in S.UR_M8], -1, 13, name='M8 clearance')
    p.cut('xy', [circle(x, y, 7.25) for x, y in S.UR_M8], S.UR_SEAT, 13, name='M8 low heads')
    p.cut('xy', [circle(x, y, 2.5) for x, y in S.M6], -1, 13, name='M6 threads')
    p.cut('xy', circle(0, 0, 25.05), -1, 3, name='Recess for the 50 mm ring')
    p.cut('xy', circle(0, 0, 15.8), 7.8, 13, name='Recess for the 31.5 mm ring')
    p.cut('xy', circle(0, 0, 13.4), 0, 9, name='Middle hole')
    p.cut('xy', circle(S.DOWEL_X, 0, 3.0), -1, 13, name='Dowel hole 6 H7')
    p.cut('xy', slot(39.5, 0, 40.5, 0, 8.08), -1, 8.5, name='Slot for the 8 mm dowel')
    p.chamfer(p.rim('z', 12), .6, 'Upper edge')
    p.chamfer(p.rim('z', 0), .6, 'Lower edge')
    return p.done()


def centring_ring_80():
    """PET-CF, printed on a flat face. 5.5 in the UR20 or UR30 flange, 2.8 in the adapter. z = 0 on the robot flange"""
    p = Part('Centring Ring 80')
    a, b, c = 24.95, 21.0, 0.6
    p.turn(rounded([(b, -5.5), (a - c, -5.5), (a, -5.5 + c), (a, 2.8 - c), (a - c, 2.8), (b, 2.8)]), NEW, name='Ring')
    return p.done()


def centring_ring():
    """PET-CF, printed upright on a flat face. 3.8 in the robot flange, 2.8 in the plate"""
    p = Part('Centring Ring')
    a, b, c = 15.7, 12.4, 0.6
    p.turn(rounded([(b, -3.8), (a - c, -3.8), (a, -3.8 + c), (a, 2.8 - c), (a - c, 2.8), (b, 2.8)]), NEW, name='Ring')
    return p.done()


def usb_flap():
    """TPU 95A, outside face on the bed. The anchor stays in the body, the flap swings away on its thin neck"""
    c, t = S.FLAP['c'], S.FLAP['t']
    e, w, h, r = S.FLAP['edge'], *S.USB_WIN
    p = Part('USB Flap')
    a = S.FLAP['anchor']
    p.ext('yz', rect(-w / 2 - e + c, -h / 2 - e + c, a + 3.4 - c, h / 2 + e - c, 3.4 - c), -t + .05, 0, NEW, name='Flap')
    p.ext('yz', rect(-w / 2 + .05, -h / 2 + .05, w / 2 - .05, h / 2 - .05, r), -t - 2.4, -t + .1, JOIN, name='Plug')
    p.cut('yz', rect(-w / 2 + 1.3, -h / 2 + 1.3, w / 2 - 1.3, h / 2 - 1.3, 1), -t - 3, -t, name='Hollow')
    p.spin(rounded([(0, 0), (1.5, 0), (1.5, 1.9), (2.4, 2.5), (1.4, 3.0), (0, 3.0)]), (-t + .05, a, 0), '-x', JOIN, 'Anchor')
    p.cut('yz', rect(w / 2 + e + .7, -10, w / 2 + e + 3.1, 10), -t - 1, -t + .7, name='Thin neck, swings here')
    return p.done()


def cable_grommet():
    """TPU 95A, outside face on the bed, slit, so that it goes over the cable"""
    g = S.GROM
    p = Part('Cable Grommet')
    r = g['bore'] / 2
    p.turn(rounded([(r, 0), (g['out'] / 2, 0), (g['out'] / 2, g['head']), (g['neck'] / 2, g['head']), (g['neck'] / 2, 2.7), (g['lip'] / 2, 3.4), (g['neck'] / 2, 4.6), (r, 4.6)]), NEW, name='Ring')
    p.cut('xy', rect(0, -.15, 10, .15), -1, 6, name='Slit')
    return p.done()
