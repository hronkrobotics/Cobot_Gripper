"""Printed parts of the two arms of OLGA Link, owner DRIVE. Designed, not built.
Arms, Lever Cover: frame of the arm, link upright. x = across (outside + on the right arm), y = front, z = along the link, origin in the lower pivot.
Knuckle Seat: frame of the finger seat. Spring Post, Spring Tube: origin in their seat on the arm, +z into the spring.

    Inner Arm      PET-CF, back (x = -9) on the bed. The channel is open to the outer arm, no supports
    Outer Arm      PET-CF, back (x = +9) on the bed
    Lever Cover    PET-CF, stands on its long rim (x = +7), so its layers look like those of the arm. Hides the lever plate
    Knuckle Seat   PET-CF, side y = -13 on the bed, the same part on both sides
    Spring Post, Spring Tube   PET-CF, flange on the bed. They guide the spring and lock it short while the arms are put together
    Pin Cap        TPU, flat on the bed. Closes the hole behind a tip pin
Left parts are mirror images. The holes of the arms print lying down and come out small, so they are drawn wide: 695 seats 13.2, pins 8.15, sleeves 7.25. Print the coupon first, run an 8 mm drill through by hand,
bond with epoxy, it fills the rest (Loctite 638 is only for metal in metal)."""
from fx import *
import params as P
from helpers import *

CAM_RM, CAM_RI = P.CAM_R + 0.8, P.CAM_R + 3.2                            # room of the cam in the outer and in the inner arm (there the soft rim guard lies between)
CAM_D = (13.0, 23.2)                                                     # its depth, y
MOT_RM = 27.4
TAPER = (59.4, 70.6)                                                     # the arm gets slimmer between these heights
CHAN = 24.5                                                              # inside of the rear wall at the wide end
KN = P.R - 8.8                                                           # above this height the knuckle needs the middle
BRG = 17.6                                                               # bottom of the seat of the 695 bearings
SHELF = P.SPR_IN[1] - .05                                                 # face of the shelf, the round seat in it ends 0.05 higher
STUD = 2.8                                                               # stud under a spring
WIRES = False                                                            # True: grooves in the knuckle and hooks in the outer arm for the four thin wires of a touch sensor
BACK = 9.0                                                               # backs of the arms, they lie on the bed
LEAN = (40.0, 60.0)                                                      # inner arm: between these heights the inside of the rear wall leans from CHAN to the tip width
LIP = 5.0                                                                # inner arm: the free edge of the rear wall is this much thicker toward the inside
CORNER = 8.0                                                             # inner arm: 45 degree fill between back and front wall
SPRING_ROOM = (13.9, 2.9)                                                # inner arm: radius of the room round the spring, round under the shelf
SHELF_UP = 0.2                                                           # inner arm: the shelf is this much thicker on the side of the knuckle


# ================================================================ helpers
def side_view(y0, y1, t0, t1, r=11.0):
    """front view of the depth: y0..y1 below, t0..t1 at the tip, soft S in between"""
    a, b = TAPER
    return rounded([(y0, -20), (y1, -20), (y1, a, r), (t1, b, r), (t1, 110), (t0, 110), (t0, b, r), (y0, a, r)])


def cam_edge():
    """lower end of the front half of the inner arm: a curve above cam and rim guard at every opening, never flatter than 45 degrees over the bed"""
    xs = (-9.5, -8, -5.5, -3, -0.5, 2, 4.5, 7, 9.5)
    zs = [top_of(CAM_RI, P.A, xs[0])]
    for a, b in zip(xs, xs[1:]):
        zs.append(max(top_of(CAM_RI, P.A, b), zs[-1] - 0.95 * (b - a)))
    pts = list(zip(xs, zs))[::-1]
    return [('M', (9.5, -30)), ('L', pts[0]), ('S', pts[1:]), ('L', (-9.5, -30)), ('L', (9.5, -30))]


def stud(cx, r, up):
    """end of a spring post or tube sits on it: half round, and 45 degrees toward the bed. up = direction of the print, +1 or -1 along x"""
    return [('M', (cx, -r)), ('A', (cx + up * r, 0), (cx, r)), ('L', (cx - up * r, 0)), ('L', (cx, -r))]


def crown(cx, z, up, top=None):
    """room in front of the round seat of a spring: the flat flange touches it in one line along y and rolls when the arms move. up = the way into the material, top = x of the highest line"""
    w, q, m = 7.0, P.CROWN - math.sqrt(P.CROWN ** 2 - 7.0 ** 2), cx if top is None else top
    e = z + up * q
    return [('M', (cx - 12.6, z - up * .8)), ('L', (cx + 12.6, z - up * .8)), ('L', (cx + 12.6, e)), ('L', (m + w, e)), ('A', (m, z), (m - w, e)), ('L', (cx - 12.6, e)), ('L', (cx - 12.6, z - up * .8))]


def tip_eye(p, up):
    """seats of the two 695 bearings, open to the inside; the pin goes in from the rear. A small flat roof (up = direction of the print) keeps sagging lines away from the bearing"""
    r = P.R
    p.hole((0, P.TIP_IN, r), '+y', P.TIP_D, BRG - P.TIP_IN, out=1, name='695 bearing, front')
    p.hole((0, -P.TIP_IN, r), '-y', P.TIP_D, BRG - P.TIP_IN, out=1, name='695 bearing, rear')
    for y0, y1 in ((P.TIP_IN - 1, BRG), (-BRG, -P.TIP_IN + 1)):
        p.cut('xz', rect(min(up * 3, up * 6.75), r - 2.6, max(up * 3, up * 6.75), r + 2.6), y0, y1, name='Flat roof over the bearing')
    p.cut('xz', circle(0, r, 4.6), -19.0, 19.0, name='Free of the inner rings')
    p.cut('xz', circle(0, r, 2.7), -30, -18.0, name='The pin goes in here')
    p.cut('xz', circle(0, r, 4.0), -30, -P.TIP_Y + 1.1, name='Pin cap')


def collar(p, y, up):
    """ring that touches only the inner ring of the 688 bearing: it keeps the arm in the middle. 9.6: the rubber seal begins at 9.68"""
    p.ext('xz', circle(0, 0, 4.8), y - up * 1.0, y + up * P.COLLAR, JOIN, name='Collar against the inner ring')


def below(h, d, bed, sx):
    """lower end of an arm round its pivot: round (radius h), but toward the bed one straight 45 degree start, d from the pivot. The arm lies on x = sx * bed"""
    k = d * math.sqrt(2)
    return [(-sx * h, -h, h - .01), (sx * (k - h), -h, min(3.8, (k - h) / .415)), (sx * bed, bed - k, 3.5)]


def outside(p, kind):
    """the outside of an arm without any room in it: one outline, slim toward the tip, one soft edge all round.
    It lies with its back on the bed: everything starts there with 45 degrees or steeper, only then it is round"""
    r, b, h = P.R, BACK, 7.8
    e, f = (P.EYE, P.FACE_OUT) if kind == 'outer' else (P.EYE_IN, P.FACE_IN)
    k = e * math.sqrt(2)
    if kind == 'outer':                                                  # back at x = +9
        q = below(e, 7.4, b, 1) + [(b, r + k - b, 3.5), (k - e, r + e, (k - e) / .4145), (-e, r + e, e - .01), (-e, r - 5, 25), (f, r - 13, 25), (f, 13, 25), (-e, 5, 25)]
    else:                                                                # back at x = -9
        tip = [(-b, r + k - b, 3.5), (e - k, r + e, (k - e) / .4145), (e, r + e, e - .01), (e, 55.0, 8), (f, 51.0, 8)]                    # wide from below the spring shelf on: the shelf hangs between the walls, not in front of them
        q = below(h, 6.7, b, -1) + tip + [(f, 13, 30), (h, 5, 30)] if kind == 'inner' else below(h, 6.6, f, 1) + tip[::-1] + [(-b, 6.5, 12), (-h, 1.5, 12)]
    p.ext('xz', rounded(q), P.ARM_B, P.ARM_F, NEW, name='Arm')
    p.ext('yz', side_view(P.ARM_B, P.ARM_F, -P.TIP_Y, P.TIP_Y), -20, 20, COMMON, name='Slim toward the tip')
    rim = lambda e, b: (b[1] > P.TIP_Y - .1 or b[4] < -P.TIP_Y + .1) and not (b[5] - b[2] < .01 and b[3] - b[0] > 6)
    if p.chamfer(p.edges(rim), 1.6, 'Soft edge, 45 degrees', must=False):
        p.fillet(p.edges(lambda e, b: (b[1] > P.ARM_F - .01 or b[4] < P.ARM_B + .01) and b[5] - b[2] > 20), 1.6, 'Soft edge, round toward the face', must=False)


# ================================================================ inner arm
def _inner(s):
    p = Part('Inner Arm ' + ('Right' if s > 0 else 'Left'))
    r, f = P.R, P.FACE_IN
    outside(p, 'inner')
    # channel for spring and outer arm; the front wall is thick, it holds the lever plate
    a, b = LEAN
    p.ext('yz', rounded([(-CHAN, -40), (P.TIP_IN, -40), (P.TIP_IN, 110), (-P.TIP_IN, 110), (-P.TIP_IN, b, 10), (-CHAN, a, 10)]), P.WEB_IN, 30, CUT, name='Channel')
    # shelf of the spring: it runs under the knuckle and ties back, front and rear wall together
    line = lambda x: KN + 1.2 + SHELF_UP - 0.386 * x                     # 0.7 below the knuckle of the closed hand
    c = p.tool('Spring shelf')
    c.ext('xz', rounded([(-7, SHELF), (16, SHELF, .6), (16, line(16), .6), (0, line(0)), (-7, line(0))]), -17, 17, NEW, name='Shelf runs into both walls')
    c.ext('xy', rounded([(-8, -17), (7.4, -17), (9.4, -14.2, .8), (9.9, -13.2, 1.5), (19, -13.2, 1), (19, 13.2, 1), (9.9, 13.2, 1.5), (9.4, 14.2, .8), (7.4, 17), (-8, 17)]), SHELF - 1, SHELF + 12, COMMON, name='It runs into the walls up to their free edge')
    p.combine(c, JOIN)
    p.cut('xz', rect(-20, KN + SHELF_UP, 20, 120), -P.TIP_IN, P.TIP_IN, name='Room for the knuckle')
    p.fillet(p.edges(lambda e, q: abs(q[2] - SHELF) < .01 and abs(q[5] - SHELF) < .01 and abs(q[0] - P.WEB_IN) < .01 and abs(q[3] - P.WEB_IN) < .01 and q[4] - q[1] > 20), 2.0, 'Shelf corner', must=False)
    w, f1, f2 = P.TIP_IN + .1, f - .03, P.EYE_IN - .03
    for k in (1, -1):
        p.ext('yz', [('M', (k * (w + .5), KN - 3)), ('L', (k * (w - .8), KN - 3)), ('L', (k * (w - .8), KN - 1.5)), ('L', (k * w, KN + SHELF_UP - .1)), ('L', (k * (w + .5), KN + SHELF_UP - .1)), ('L', (k * (w + .5), KN - 3))], P.WEB_IN - 1, 7.6, JOIN, name='Upper corner of the shelf')
    # corners under the shelf: the springs pull here day and night. The walls grow round the spring, the flange of the post keeps its room also when it sits 0.4 beside the middle
    a, q = SPRING_ROOM
    c = p.tool('Walls grow round the spring')
    c.ext('yz', [[('M', (k * 15.0, SHELF + .3)), ('L', (k * 15.0, 52.0)), ('L', (k * 14.2, 52.0)), ('L', (k * 9.0, 57.2)), ('L', (k * 9.0, SHELF + .3)), ('L', (k * 15.0, SHELF + .3))] for k in (1, -1)], P.WEB_IN - 1, f2, NEW, name='Block in both corners')
    c.spin([('M', (0, 30)), ('L', (a, 30)), ('L', (a, SHELF - q)), ('A', (a - q * .293, SHELF - q * .293), (a - q, SHELF)), ('L', (0, SHELF)), ('L', (0, 30))], (P.SPR_IN[0], 0, 0), '+z', CUT, 'Room of the spring, round under the shelf')
    c.ext('xz', rounded([(-20, 40), (f1, 40), (f1, 51.0, 8), (f2, 55.0, 8), (f2, 70), (-20, 70)]), -30, 30, COMMON, name='It ends with the wall')
    p.combine(c, JOIN)
    # rear wall: the grip bends it, its free edge toward the outer arm is the weak place. It grows to the inside with 45 degrees
    a, b = LEAN
    e, q = LIP, LIP + 2.0
    g = lambda y: a + (y + CHAN) * (b - a) / (CHAN - P.TIP_IN)           # height of the leaning wall at y
    c = p.tool('Thicker edge of the rear wall')
    c.ext('yz', rounded([(-CHAN - .5, 5), (-CHAN + e, 5), (-CHAN + e, g(-CHAN + e), 30), (-15.0, g(-15.0)), (-16.0, 62.0), (-CHAN - .5, 56.0)]), f - q, f, NEW, name='Edge')
    c.cut('xy', [('M', (f - q - 1, -CHAN - 1)), ('L', (f - q, -CHAN - 1)), ('L', (f + 1, -CHAN + q)), ('L', (f + 1, -10)), ('L', (f - q - 1, -10)), ('L', (f - q - 1, -CHAN - 1))], 0, 70, name='45 degrees, it prints without support')
    p.combine(c, JOIN)
    # corner of back and front wall: it was sharp, a push from the side opens it. Its lower end runs out toward the motor
    a, z0 = CORNER, 14.0
    c = p.tool('Corner of back and front wall')
    c.ext('xy', [('M', (P.WEB_IN - .3, P.TIP_IN - a - .3)), ('L', (P.WEB_IN + a + .3, P.TIP_IN + .3)), ('L', (P.WEB_IN - .3, P.TIP_IN + .3)), ('L', (P.WEB_IN - .3, P.TIP_IN - a - .3))], z0, 50.0, NEW, name='45 degrees')
    c.cut('xz', [('M', (P.WEB_IN, z0 - 1)), ('L', (P.WEB_IN + 12, z0 - 1)), ('L', (P.WEB_IN + 12, z0 + 12)), ('L', (P.WEB_IN, z0)), ('L', (P.WEB_IN, z0 - 1))], 0, 20, name='Runs out toward the motor')
    p.combine(c, JOIN)
    p.cut('xz', crown(*P.SPR_IN, 1, P.CROWN_IN), -12.6, 12.6, name='Round seat, the post rolls on it')
    p.ext('xy', stud(P.SPR_IN[0], 4.6, 1), SHELF - STUD, SHELF + 1, JOIN, name='Stud in the spring post')
    # rear pivot
    low = below(7.8, 6.7, BACK, -1)
    p.ext('xz', rounded(low + [(-BACK, 7.8), (7.8, 7.8, 7.79)]), P.ARM_B, -13.2, JOIN, name='Hub')
    low = [(9.2, -8.1, 7.4)] + below(8.1, 7.2, BACK, -1)[1:]             # as much plastic round the pin as the motor leaves: 0.6 of air. It ends early, a push from the side slides this arm toward the shelf of the outer arm
    p.ext('xz', rounded(low + [(-BACK, 7.8), (9.2, 7.8, 7.4)]), P.ARM_B, -14.8, JOIN, name='Thicker hub round the pin')
    p.ext('xz', rounded([(-6, 8.4), (-6, -3.2, 1), (-2.3, -6.9, 2), (3.2, -7.1, 1), (3.2, 3.4, 1), (-3, 8.4, 1)]), -14, -10.6, JOIN, name='Hub, open side to the spring')
    collar(p, P.ARM_B, -1)
    p.hole((0, P.ARM_B - 0.8, 0), '+y', P.PIN_D, 40, name='Pin 8 x 24')
    p.cut('xz', rect(-20, -20, 20, 4), -10.6, 40, name='Nothing of the arm beside the motor')
    p.cut('xz', rect(-20, -20, 20, 12), 10.6, 40, name='Nothing of the arm beside the motor plate')
    # front half: free of the cam, flat for the lever plate, steel sleeves
    p.cut('xz', cam_edge(), CAM_D[0], 40, name='Room for the cam')
    a, b = P.LEV_Y
    p.cut('xz', rounded([(-7.4, -30), (20, -30), (20, P.LEV_END + .15), (-7.4, P.LEV_END + .15, 3.1)]), a, 40, name='Bed of the lever plate, open to the upper side')
    c, t = P.COVER_END + .2, P.COVER_Y[0] - .1
    p.cut('xz', rect(5.5, 50, 20, c), a, 40, name='Room for the rim of the cover: rim and skin end at one height')
    p.ext('yz', [('M', (t, -40)), ('L', (40, -40)), ('L', (40, c)), ('L', (P.ARM_F, c)), ('L', (t, c + P.ARM_F - t)), ('L', (t, -40))], -20, 20, CUT, name='Bed of the cover, its upper edge hooks under the skin')
    p.cut('xz', [hexagon(P.LEV_X, q, P.SLEEVE_AF, 30) for q in P.LEV_S], a - 8.05, a + 1, name='M4 steel sleeves 7 x 8, bonded')
    tip_eye(p, 1)
    if s < 0:
        p.mirror('yz')
    return p.done()


def inner_arm_right():
    return _inner(1)


def inner_arm_left():
    return _inner(-1)


def _cover(s):
    """skin over the lever plate, 1.4 thick, with a rim that hides the upper edge of the plate. It is printed standing on this rim, so its layers look like those of the arm.
    Upper edge hooks under the skin of the arm, the lower end sits on the pivot pin, one M2.5 screw that the shell hides"""
    p = Part('Lever Cover ' + ('Right' if s > 0 else 'Left'))
    y0, y1 = P.COVER_Y
    c, a, x = P.COVER_END, P.LEV_Y[0] + .1, 5.6
    outside(p, 'cover')
    p.cut('xz', rect(-20, -30, 20, 130), P.ARM_B - 1, a, name='Nothing behind the rim')
    p.cut('xz', [rect(-20, -30, x, 130), rect(x - 1, -30, 20, 11), rect(x - 1, c, 20, 130)], a - 1, y0, name='Only the skin and the rim')
    p.cut('xz', rect(x - 1, 10, 20, 23.5), a - 1, y0 - 1.1, name='The rim is low beside the cam')
    p.ext('xz', rect(x - .2, -.8, P.FACE_IN, 12), y0, y1, JOIN, name='Full edge inside the body, it stands on the bed')
    p.ext('yz', rounded([(y1 + 1, c), (y1, c), (y0, c + y1 - y0), (y0 - 1, c + y1 - y0), (y0 - 1, 130), (y1 + 1, 130)]), -20, 20, CUT, name='Upper edge hooks under the arm')
    p.ext('xz', circle(0, 0, 4.8), y1 - .5, P.ARM_F + P.COLLAR, JOIN, name='Collar against the inner ring')
    p.cut('xz', slot(0, -.5, 0, 0, 8.3), y0 - 1, y1 + 2, name='Sits on the pivot pin, a little long: the cover swings in over it')
    p.hole((0, y1, P.COVER_SCREW), '-y', 2.8, 4, head=5.7, name='M2.5 countersunk')
    if s < 0:
        p.mirror('yz')
    return p.done()


def lever_cover_right():
    return _cover(1)


def lever_cover_left():
    return _cover(-1)


# ================================================================ outer arm
def _outer(s):
    p = Part('Outer Arm ' + ('Right' if s > 0 else 'Left'))
    r, e, f, w = P.R, P.EYE, P.FACE_OUT, P.WEB_OUT
    outside(p, 'outer')
    a, b = 46.0, 60.0
    p.ext('yz', rounded([(-CHAN, -40), (CHAN, -40), (CHAN, a, 10), (P.TIP_IN, b, 10), (P.TIP_IN, 110), (-P.TIP_IN, 110), (-P.TIP_IN, b, 10), (-CHAN, a, 10)]), -30, w, CUT, name='Channel')
    p.cut('xz', rounded([(-20, KN), (6.8, KN), (6.8, r + 1), (20, r + 1), (20, 120), (-20, 120)]), -P.TIP_IN, P.TIP_IN, name='Room for the knuckle, closed toward the outside')
    v, t = P.TIP_IN, 5.2                                                 # t: inside of the thicker back
    p.ext('xz', rounded([(7.2, 60.0), (w, 60.0), (t, 62.5, 2), (t, r - 2.1), (6.8, r + .4), (7.2, r + .4)]), -v - .3, v + .3, JOIN, name='Thicker back between the eyes. Below the pins the knuckle stays away from it')
    for q, z0, z1, x, nm in ((1.6, 62, r + 1, 6.8, 'Back runs into the eyes'), (2.6, 62.3, r - 3.7, t, 'Thicker back runs into the eyes'), (4.0, 62.4, r - 5.4, t, 'Gusset below the knuckle'), (5.5, 62.5, KN - 2.6, t, 'Gusset below the knuckle, wide')):
        for k in (1, -1):
            p.ext('xy', [('M', (x + .4, k * (v + .3))), ('L', (x + .4, k * (v - q))), ('L', (x, k * (v - q))), ('A', (x - q * .293, k * (v - q * .293)), (x - q, k * v)), ('L', (x - q, k * (v + .3))), ('L', (x + .4, k * (v + .3)))], z0, z1, JOIN, name=nm)
    c = P.COVER_END + .1
    p.cut('yz', rect(P.ARM_F - .4, c - .2, P.ARM_F + 1, c + .2), -20, 20, name='Line like the edge of the lever cover')
    p.cut('xz', rect(-30, -30, 30, 0), -10.6, 10.6, name='Nothing below the shelf')
    # hubs and the shelf of the spring between them
    t = P.SPR_OUT[1] + .05                                               # face of the shelf, the round seat in it ends 0.05 lower
    for y0, y1 in ((P.ARM_B, -10.4), (10.4, P.ARM_F)):
        p.ext('xz', rounded(below(e, 7.4, BACK, 1) + [(e, e, e - .01), (-e, e, e - .01)]), y0 + (.6 if y0 < 0 else 0), y1 - (.6 if y1 > 0 else 0), JOIN, name='Hub')
    sh = [(e, t), (e, -3, 3), (5, -7.0, 5), (-7, -5.2, 8), (-19.6, .2, 1.2), (-19.6, t, .8)]
    c = p.tool('Spring shelf')
    c.ext('xz', rounded(sh), -12.6, 12.6, NEW, name='Shelf')
    c.ext('xy', rounded([(e + 1, -12.6), (e + 1, 12.6), (-12.6, 12.6, 3), (-19.6, 6.0, 3), (-19.6, -6.0, 3), (-12.6, -12.6, 3)]), -20, 20, COMMON, name='Its corners are free of the inner arm')
    p.combine(c, JOIN)
    p.cut('yz', rounded([(-7.5, -20), (7.5, -20), (7.5, .8, 3), (-7.5, .8, 3)]), -30, 4, name='Hollow under the shelf')
    p.ext('xz', rounded([(e, t - 1), (w - .5, t - 1), (w - .5, 13), (e, 13)]), -CHAN - 1, CHAN + 1, JOIN, name='Back runs into the shelf')
    p.cut('xy', circle(P.SPR_OUT[0], 0, 12.9), t, t + 8, name='Seat of the spring tube')
    p.cut('xz', crown(*P.SPR_OUT, -1, P.CROWN_OUT), -12.6, 12.6, name='Round seat, the tube rolls on it')
    p.ext('xy', stud(P.SPR_OUT[0], 4.6, -1), t - 1, t + STUD, JOIN, name='Stud in the spring tube, as wide as the one of the inner arm: the spring may go in either way round')
    collar(p, P.ARM_B, -1)
    collar(p, P.ARM_F, 1)
    p.hole((0, P.ARM_B - 0.8, 0), '+y', P.PIN_D, 29.5 - 10.5, name='Pin 8 x 24, rear')
    p.hole((0, P.ARM_F + 0.8, 0), '-y', P.PIN_D, 29.5 - 10.5, name='Pin 8 x 24, front')
    # room for the cam
    zs = (-13, -10.5, -8, -5.5, -3, 0, 3, 6, 9, 12)
    pts = [(side_of(CAM_RM, P.B, z), z) for z in zs]
    pts = [(min(x, 5.6), z) for x, z in pts]
    p.cut('xz', [('M', (-30, -13)), ('L', pts[0]), ('S', pts[1:]), ('L', (-30, 12)), ('L', (-30, -13))], CAM_D[0] + 1.4, 40, name='Room for the cam, open to the front: the cam goes in after the arms')
    # four thin wires from the finger to the palm
    for k, z in enumerate((14.0, 33.0, 52.0) if WIRES else ()):
        y = -17.2
        p.ext('xz', rect(w - 5.2, z - 1.5, w + 1, z + 1.5), y - 2.6, y + 2.6, JOIN, name=f'Wire hook {k + 1}')
        p.cut('xy', [circle(w - 2.2, y, 1.6), rect(w - 6, y - .45, w - 2.2, y + .45)], z - 2, z + 2, name=f'Wire hook {k + 1}, press the wires in')
    tip_eye(p, -1)
    if s < 0:
        p.mirror('yz')
    return p.done()


def outer_arm_right():
    return _outer(1)


def outer_arm_left():
    return _outer(-1)


# ================================================================ knuckle, caps
def knuckle():
    """Finger seat: flat 34 x 27, slot for a steel nut M5, cross groove. The two pins 5 x 36 are bonded in it. The inner rings of the bearings touch the collars on its upper side
    (y = +13.5) and a loose shim 5 x 7 x 0.5 on the flat side that lies on the bed (y = -13)"""
    p = Part('Knuckle Seat')
    c, x0 = (P.T_PAD, -P.H_SEAT), P.SEAT_X0
    d = (c[0] + P.OFF[0], c[1] + P.OFF[1])
    n, b = P.KN_Y, P.KN_BED
    q = 6.0
    k = math.atan2(d[1] - c[1], d[0] - c[0]) - math.pi / 2               # direction square to the lower side
    lo = lambda o: (o[0] + q * math.cos(k), o[1] + q * math.sin(k))
    out = [(x0, 0, 1.0), (x0, -7.6, 9), (c[0] - 7.2, c[1] - 5.8, 5.5), (*lo(((c[0] + d[0]) / 2 - 2, (c[1] + d[1]) / 2 + .3)), 0), (*lo((d[0] + 2.4, d[1] - .4)), 5), (d[0] + 6, d[1] + 1.5, 5), (36, 0, 1.0)]
    p.ext('xz', rounded(out), -b, n, NEW, name='Knuckle')
    for y in (n, -b):
        p.chamfer(p.rim('y', y), 0.6, 'Soft edge', must=False)
    for o in (c, d):
        p.cut('xz', circle(*o, 7.6), n - .4, n + 1, holes=[circle(*o, 3.25)], name='Free of the outer ring and of the seal')
    p.cut('xz', [circle(*c, 2.52), circle(*d, 2.52)], -20, 20, name='Pins 5 x 36, bonded')
    k = P.KN_NUT                                                         # the screw of the finger pulls the flange of the nut up against the plastic. The nut goes in from the front, later the arm covers the slot
    h, b, e, z = k['w'] / 2, k['bump'], k['w'] / 2 / math.cos(math.pi / 6), k['z']
    half = [(0, -e), (h, -e / 2), (h, 5.0), (h - b, 5.3), (h - b, 5.6), (h, 5.9), (h, n + 1)]
    p.cut('xy', rounded([(k['x'] + u, y) for u, y in half] + [(k['x'] - u, y) for u, y in half[:0:-1]]), z - k['deep'], z, name='Slot for the nut M5, two small ribs hold it')
    top = 0
    for low, r in k['steps']:
        arc = [(k['x'] + r * math.sin(math.radians(q)), -r * math.cos(math.radians(q))) for q in range(-90, 91, 10)]
        p.cut('xy', rounded([(k['x'] - r, n + 1), *arc, (k['x'] + r, n + 1)]), z - low, z - top, name=f'Room for the flange of the nut, {low} deep')
        top = low
    p.hole((k['x'], 0, 0), '-z', k['screw'], 3.0, name='Screw M5')
    p.cut('xy', rect(30 - 3.025, -20, 30 + 3.025, 20), -2.2, 1, name='Key slot')
    p.cut('xz', rounded([(19.8, -6.2, 1.5), (25.4, -6.2, 1.5), (25.4, -30), (19.8, -30)]), -9.5, 9.5, name='Light pocket')
    # wires of a touch sensor: down the back, across to the rear
    if not WIRES:
        return p.done()
    x = 34.3                                                             # floor of the groove. Every roof leans out with 45 degrees
    roof = lambda a, b: rounded([(x, a), (x, b), (x + 4, b + 4), (x + 4, a)])
    p.cut('xy', roof(7.4, 9.4), -6.4, 1, name='Groove for four thin wires, down from the finger')
    p.cut('xy', roof(-11.6, 9.4), -6.4, -3.4, name='Groove across to the rear')
    p.cut('xy', roof(-11.6, -9.6), -30, -3.4, name='Groove down to the arm')
    return p.done()


def pin_cap():
    """pull it out with a needle"""
    p = Part('Pin Cap')
    p.ext('xz', circle(0, 0, 4.0), 0, 1.05, NEW, name='Disc')
    p.ext('xz', circle(0, 0, 2.6), 0, 2.2, JOIN, name='Plug')
    return p.done()


# ================================================================ spring cartridge
FL = P.FLANGE                                                            # flange under each end of the spring
POST_L, TUBE_L = 42.0, 39.6                                              # over all, from the seat
LUG = (4.0, 4.5, 8.3)                                                    # width, height, radius. The lower face carries the locked spring, 37.5 over the seat
# seat to seat: longest, shortest, locked short. At 0 mm the seats are 66.0 apart, at 140 mm 47.3
FREE_L, WORK_L, LOCK_L = 67.5, 46.6, 58.3
# the post can turn only at these lengths. LOCK to WORK: that is the hand at 74 to 88 mm. LOCK to the way out: 1.5 mm shorter, only a vise gets there. So a locked spring cannot fly apart when somebody bumps it
TURN_L, OUT_L = (54.6, 56.6), (52.6, 53.1)


def _flange(p):
    p.ext('xy', circle(0, 0, 12.4), 0, FL, NEW, name='Flange')
    p.rcut(rounded([(10.4, -1), (13, -1), (13, 1.0), (10.4, 0)]), name='Flat cone on the edge: free of the round under the shelf of the arm')
    p.cut('xy', sector(11.3, 14, 15, 6.5, 12), -1, FL + 1, name='Notches: turn it with a small screwdriver')


def _marks(p, at, lines, name):
    """lines on the edge of a flange, twice: front and rear"""
    q = []
    for a in (at, at + 180):
        for d in ((0,) if lines == 1 else (-4.6, 4.6)):
            c, s = math.cos(math.radians(a + d)), math.sin(math.radians(a + d))
            q.append(rounded([(r * c - w * s, r * s + w * c) for r, w in ((11.7, -.45), (13, -.45), (13, .45), (11.7, .45))]))
    p.cut('xy', q, -1, FL + 1, name=name)


def spring_post():
    """one line on the edge of its flange. It stands at the ONE line of the tube = WORK, or at the TWO lines = LOCK"""
    p = Part('Spring Post')
    _flange(p)
    p.ext('xy', circle(0, 0, 6.75), 0, POST_L, JOIN, name='Post')
    p.spin(rounded([(0, 1), (9.5, 1), (9.5, FL + .3, .5), (8.3, FL + 1.6, 3), (6.75, FL + 3.8, 4), (6.75, FL + 6), (0, FL + 6)]), (0, 0, 0), '+z', JOIN, 'Thick neck: the flange stands on a line and wants to bend there')
    p.ext('xy', sector(5.5, LUG[2], 0, 13.5, 2), POST_L - LUG[1], POST_L, JOIN, name='Two lugs')
    n = 3.0
    p.rcut(rounded([(0, -1), (5, -1), (5, 3.4), (n, 5.4), (n, POST_L + 1), (0, POST_L + 1)]), name='Hollow, sits on the stud. Thick wall behind the lugs')
    _marks(p, -60, 1, 'One line')
    return p.done()


def spring_tube():
    """marks on the edge of its flange: one line = WORK, two lines = LOCK, the arrow shows the way from LOCK to WORK"""
    p = Part('Spring Tube')
    _flange(p)
    p.ext('xy', circle(0, 0, 9.55), 0, TUBE_L, JOIN, name='Tube')
    p.chamfer(p.rim('z', TUBE_L), .8, 'Lead-in for the spring', must=False)
    p.rcut(rounded([(0, -1), (5.1, -1), (5.1, 3.2), (7.1, 3.9), (7.1, TUBE_L + 1), (0, TUBE_L + 1)]), name='Bore, with a floor: the flange stands on a line and wants to bend there')
    top = lambda L: L - POST_L + LUG[1]                                  # upper face of the lugs over the seat of the tube, L = seat to seat
    q = LUG[2] + .3
    a, b = top(TURN_L[0]) - LUG[1], top(TURN_L[1])
    c, d = top(OUT_L[0]) - LUG[1], top(OUT_L[1])
    g = lambda mid, half, z0, z1, nm: p.cut('xy', sector(6.0, q, mid, half, 2), z0, z1, name=nm)
    g(0, 17, top(WORK_L) - LUG[1] - .5, top(FREE_L), 'WORK: long slot, the lugs run in it')
    g(60, 17, c, top(LOCK_L), 'LOCK: notch, locked short')
    g(120, 17, c, TUBE_L + 1, 'Way in from above')
    g(30, 47, a, b, 'From LOCK to WORK')
    g(90, 47, c, d, 'From the way in to LOCK, deeper')
    _marks(p, 60, 1, 'One line: WORK')
    _marks(p, 120, 2, 'Two lines: LOCK')
    for k in (1, -1):
        p.cut('xz', rounded([(-1.2 * k, .6), (1.3 * k, 1.5), (-1.2 * k, 2.4)]), *sorted((11.75 * k, 13.0 * k)), name='Arrow: turn the line of the post this way')
    return p.done()
