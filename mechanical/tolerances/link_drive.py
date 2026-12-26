"""link_drive.py: tolerance stacks of the drive of OLGA Link (motor, motor plate, cam, rollers, levers, stops, springs).

    python link_drive.py            writes results/link_drive.csv, two pictures and link_drive.md
Dimensions: ../link/params.py by import. Limits: process.json. Everything is calculated, nothing is built or measured.
World frame like params.py: x = opening, y = front, z = to the fingertips. An error is real minus drawn."""
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LINK = os.environ.get('OLGA_LINK', os.path.join(os.path.dirname(HERE), 'link'))       # another copy of the CAD for trials
sys.path[:0] = [HERE, LINK]
import params as P                                                        # noqa: E402
from stack import Stack, layer_steps, expansion, write_csv                # noqa: E402

rad, cos, sin, hyp = math.radians, math.cos, math.sin, math.hypot
OUT = os.path.join(HERE, 'results')
YB = -36.0                                                                # params_body.py: rear face on the bed
BOARD_TOP = 13.2                                                          # common/olga_shared.py
SHELF_T = 2.0                                                             # pad, common/fingers.py PAD_T
OURS = 'our estimate: '
CSK = (-.1, .1, 'normal', OURS + 'cone by hand off its hole, sources_metal.md part 6')
SEAT = (-.05, .05, 'uniform', OURS + '688 in its seat 16.10, half of the glue gap')
ROD = (-.05, .05, 'uniform', OURS + '8 mm rod in the drilled hole (print_hole_drilled), half of the gap')
BED = (-.10, .10, 'uniform', OURS + 'shank 12.4 in the bed 12.55, half of the play and of the size errors')
PIN = (-.02, .02, 'uniform', 'pin g6 in +0.01/+0.03: gap 0.014 to 0.044, half of it')


def rows(raw):
    q = '_raw' if raw else '_tuned'
    return dict(xy='print_xy' + q, scale='print_scale' + q, slot='print_slot' + q, anod='anod_hard_groove' + ('_raw' if raw else ''),
                boss=(-.12, .12, 'uniform', 'half of the play, recess +/-0.2 not measured') if raw else (-.06, .06, 'uniform', 'half of the play, recess measured'),
                pin=(-.5, .5, 'normal', 'JLCMC states no length tolerance, twice the ISO figure') if raw else (-.25, .25, 'normal', 'ISO 8734 for 10 long: 9.75 to 10.25, https://www.fasteners.eu/standards/ISO/8734/'),
                lever='cnc_pos')


# ================================================================ mechanism: what a small error does to one finger
def groove_at(o, side):
    """roller against the groove: closing push n, way of the groove t, lever arm, path per rad (all for the real opening o)"""
    q = lambda f: (lambda x, z: np.array((side * x, z - P.MZ)))(*P.roller(P.theta(P.opening(f))))
    f0, e = P.phi(o), .05
    a, b, c = q(f0 - e), q(f0), q(f0 + e)
    v = (c - a) / rad(2 * e) - np.array((b[1], -b[0]))                     # roller seen from the turning cam
    speed = hyp(*v)
    t = v / speed
    n = np.array((-t[1], t[0]))
    piv = np.array((side * P.A[0], P.A[1] - P.MZ))
    r = b - piv
    m = r[0] * n[1] - r[1] * n[0]
    if m * side < 0:                                                      # n shall close: roller moves outside, away from the middle
        n, m = -n, -m
    return dict(n=n, t=t, arm=abs(m), speed=speed, lever=r / hyp(*r), r=hyp(*b))


W_ROLL = (P.ROLL_Y - P.BRG_B) / (P.BRG_F - P.BRG_B)                       # the roller sits near the front bearing
LUG = np.array([(x, z) for x, z in P.LUGS])
C0 = LUG.mean(axis=0)


def finger(o, s, e, G={}):
    """outward shift of the pad of side s and shift of its roller along the groove, for errors e (dict, linear)"""
    k = (o, s)
    if k not in G:
        G[k] = groove_at(min(o, 139.999) if o < 140 else o, s)
    g, th = G[k], rad(P.theta(o))
    v = lambda n: np.array((e.get(n + ' x', 0.0), e.get(n + ' z', 0.0)))
    S = 'R' if s > 0 else 'L'
    A = np.array((s * P.A[0], P.A[1]))
    cam = sum((v(f'{q} {i}') for q in ('Lug hole', 'Insert', 'Cone in the ear', 'Hole in the ear') for i in (1, 2, 3)), np.zeros(2)) / 3
    cam = cam + sum((v(f'{q} {i}') for q in ('Motor hole in the plate', 'Cone at the motor', 'Hole of the motor') for i in (1, 2, 3)), np.zeros(2)) / 3
    cam = cam + v('Run-out of the motor') + v('Boss in the recess')
    # back shell shrinks round the middle of the lugs, front shell round its two posts
    sb, sf, kb, kf = (e.get(q, 0.0) for q in ('Shrinkage back shell', 'Shrinkage front shell', 'Skew back shell', 'Skew front shell'))
    d, f0 = A - C0, A - np.array((0.0, 64.6))
    cam = cam + sb * (np.array((0.0, P.MZ)) - C0) + np.array((kb * (P.MZ - C0[1]), 0.0))
    rear = v('Rear seat ' + S) + v('Rear bearing in its glue ' + S) + sb * d + np.array((kb * d[1], 0.0))
    front = v('Front seat ' + S) + v('Front bearing in its glue ' + S) + sum((v(f'{q} {i}') for q in ('Post', 'Socket') for i in (1, 2)), np.zeros(2)) / 2 + sf * f0 + np.array((kf * f0[1], 0.0))
    ar, am = (1 - W_ROLL) * rear + W_ROLL * front, .5 * (rear + front)
    dp = ar + g['lever'] * (e.get('Lever length ' + S, 0) + e.get('Pin 8 in the plate ' + S, 0) + e.get('Pin 5 in the plate ' + S, 0))
    rel = dp - cam
    play = e.get('Play of the groove ' + S, 0.0) * e.get('_wall', 1.0) / 2 + e.get('Groove place ' + S, 0.0) + e.get('Roller run-out ' + S, 0.0)
    dth = (float(g['n'] @ rel) - play) / g['arm']                         # springs press the roller to the closing wall
    beta = (e.get('Lever plate in its bed ' + S, 0) + e.get('Place of the bed ' + S, 0)) / 50.0
    x = s * am[0] + P.R * cos(th) * (dth + beta) + sin(th) * (e.get('Arm length ' + S, 0) + P.R * e.get('Shrinkage jig', 0)) + .5 * e.get('Plate hole to rear hole ' + S, 0)
    x += cos(th) * e.get('Tip seats against the bed of the plate ' + S, 0)
    x -= sum(e.get(q + ' ' + S, 0) for q in ('Knuckle, pin hole to key slot', 'Key in its slot', 'Finger, key to pad face', 'Pad thickness')) + 28.0 * e.get('Shrinkage finger ' + S, 0)
    return x, float(g['t'] @ rel) + e.get('End of the groove ' + S, 0.0)


def names(q):
    """[(name, limits, options)] of all errors between motor and pad"""
    out = []
    a = lambda n, t, **k: out.append((n, t, k))
    xz = lambda n, t: [a(f'{n} {c}', t) for c in 'xz']
    for i in (1, 2, 3):
        xz(f'Lug hole {i}', 'print_pos'); xz(f'Insert {i}', 'insert_pos'); xz(f'Cone in the ear {i}', CSK); xz(f'Hole in the ear {i}', 'laser_pos')
        xz(f'Motor hole in the plate {i}', 'laser_pos'); xz(f'Cone at the motor {i}', CSK); xz(f'Hole of the motor {i}', 'motor_small')
    xz('Run-out of the motor', (-.1, .1, 'uniform', 'motor_runout, half of 0.2'))
    xz('Boss in the recess', q['boss'])
    for i in (1, 2):
        xz(f'Post {i}', 'print_pos'); xz(f'Socket {i}', 'print_pos')
    for n in ('back shell', 'front shell', 'jig', 'finger R', 'finger L'):
        a('Shrinkage ' + n, q['scale'], length=1.0)
    for n in ('back shell', 'front shell'):
        a('Skew ' + n, 'print_skew', length=1.0)
    for S in 'RL':
        xz('Rear seat ' + S, 'print_pos'); xz('Rear bearing in its glue ' + S, SEAT); xz('Front seat ' + S, 'print_pos'); xz('Front bearing in its glue ' + S, SEAT)
        a('Groove place ' + S, 'cnc_pos'); a('Roller run-out ' + S, (-.0075, .0075, 'uniform', 'bearing_runout_outer, half'))
        a('Play of the groove ' + S, (.04, .118, 'normal', 'groove 13.10 +0.05/0, hard layer, bearing 13.00 0/-0.008'))
        a('Lever length ' + S, q['lever']); a('Pin 8 in the plate ' + S, PIN); a('Pin 5 in the plate ' + S, PIN)
        a('Lever plate in its bed ' + S, BED); a('Place of the bed ' + S, 'print_pos'); a('Plate hole to rear hole ' + S, ROD); a('Arm length ' + S, 'print_pos'); a('Tip seats against the bed of the plate ' + S, 'print_height_own')
        a('Knuckle, pin hole to key slot ' + S, q['xy']); a('Key in its slot ' + S, (-.075, .075, 'uniform', 'key 5.90 in 6.05, half of the play'))
        a('Finger, key to pad face ' + S, q['xy']); a('Pad thickness ' + S, 'tpu_all')
    return out


PADS = ('Knuckle', 'Key', 'Finger', 'Pad thick', 'Shrinkage finger')


def fill(st, q, weights, o, along=0.0, only=None):
    """adds all errors to a linear stack. weights = (right, left) of the outward shift of the pads"""
    for n, t, k in names(q):
        if only and not only(n):
            continue
        g = sum(w * finger(o, s, {n: 1.0})[0] for w, s in zip(weights, (1, -1)) if w)
        if abs(g) > 1e-9:
            st.add(n, 0.0, t, gain=g, **k)
    return st


# ================================================================ stacks
def grouped(st):
    """biggest contributors, equal errors of several places added up"""
    d = {}
    for key, p, mem in st.result.sensitivity:
        n = re.sub(r'( [123])?( [RL])?( [xz])?$', '', key)
        n = re.sub(r' [123]$', '', re.sub(r' [RL]$', '', n))
        d[n] = d.get(n, 0) + p
    return sorted(d.items(), key=lambda v: -v[1])


def weights_plane(p):
    """how the heights of the three lugs count at the place p (x, z)"""
    m = np.vstack((LUG.T, np.ones(3)))
    return np.linalg.solve(m, np.array((*p, 1.0)))


H = lambda y: y - YB                                                      # height over the bed of the back shell
floor_of = lambda v: layer_steps(H(P.CHEEK_B - v['seat']), .2).printed     # floor of the bearing seat over the bed, in both shells the same: 1.4 as drawn, 1.6 changed
RULE = .5                                                                # step 7: least air between lever plate and cam
OLD = dict(front=22.4, floor=17.8, out=None, seat=5.05, word='as drawn')  # cam and depth of the 688 seats as drawn, pin set by its front end
NEW = dict(front=22.2, floor=17.5, out=4.6, seat=4.9, word='with the changes')      # params.py CAM_Y and GROOVE_Y, params_body.py BRG_D, tools.py


WAY = (0, 15, 30, 50, 70, 90, 110, 128, 140)                              # openings that are looked at: the rollers run from 36 to 11 mm beside the motor axis
_pl = [(P.roller(P.theta(o)), rad(P.phi(o))) for o in WAY]
_W = np.array([weights_plane(p) for p, _ in _pl])                          # share of the three lugs
_R = np.array([hyp(p[0], p[1] - P.MZ) for p, _ in _pl]) / 18.0             # the wobble is measured at the edge of the turning face, radius 18
_A = np.array([math.atan2(p[1] - P.MZ, p[0]) + f for p, f in _pl])         # place of the roller on the cam
_D = np.array([(p[0] - P.A[0], p[1] - P.A[1]) for p, _ in _pl]) / 64.2     # roller beside its pivot, over the distance of the two bearings


def leaning(st):
    """errors whose effect changes over the way of the hand"""
    for i in (1, 2, 3):
        st.add(f'One lug higher than the others {i}', 0, 'print_height_own')
        st.add(f'Insert stands proud {i}', 0, (0, .05, 'uniform', OURS + 'step 1 says flush and never deeper, checked with a ruler'))
    st.add('Turning face wobbles', 0, (0, .1, 'uniform', 'motor_runout: 0.2 in all, half of it to each side, at radius 18'))
    st.add('Place of the high spot', 0, (0, 360, 'uniform', 'anywhere'), unit='deg')
    for c in 'xz':
        st.add('Pivot axis leans ' + c, 0, (-.21, .21, 'normal', 'front against rear bearing: print_pos of seats, posts and sockets, half of the glue gaps, root sum square'))
    st.add('Lever plate not square to its axis', 0, (-.062, .062, 'normal', 'print_skew and 0.05 on the 50 mm of the bed, at the roller'))


def lean(d):
    """the same as air, one line for each opening of WAY"""
    g = -sum(np.outer(_W[:, i], np.atleast_1d(d[f'One lug higher than the others {i + 1}'] + d[f'Insert stands proud {i + 1}'])) for i in range(3))
    g = g - _R[:, None] * d['Turning face wobbles'] * np.cos(_A[:, None] - np.radians(d['Place of the high spot']))
    return g + _D[:, :1] * d['Pivot axis leans x'] + _D[:, 1:] * d['Pivot axis leans z'] + d['Lever plate not square to its axis']


def over_the_way(st, sign=1, closed=False):
    """turns the straight chain into one that finds the worst place of the way. closed = only the closed hand, as in the check of step 7"""
    gain = {c.name: c.gain for c in st.items}
    for c in st.items:
        c.gain = 1.0
    leaning(st)
    return st.chain(lambda d: sum(g * d[n] for n, g in gain.items()) + (lean(d)[0] if closed else (lean(d) if sign > 0 else -lean(d)).min(0)))


def axial(st, q, v, what, sign=1, done=True):
    """air along y with the arm pushed to the rear bearing. what: 'plate' to the front face of the cam, 'roller' or 'pin' to the floor of the groove"""
    add = lambda n, x, tol, gain=1.0, **k: st.add(n, x, tol, gain=sign * gain, **k)
    seat, lug = floor_of(v), layer_steps(H(P.YR), .2).printed
    # cam side: floor of the bearing seat, lug, motor plate and motor, cam
    add('Height of the lugs over the bearing seats', lug - seat, 'print_height_tall', gain=-1)
    add('Motor plate not flat', 0, (-.1, .1, 'uniform', 'drawing: flat within 0.1 (sheet_flat_90_tuned)'), gain=-1)
    add('Turning face over the fixed ring', P.YM - P.YR, 'motor_small', gain=-1)
    add('Cam, front face over the boss', v['front'] - P.YM, 'cnc_m_30', gain=-1)
    add('Hard layer', 0, (.04, .06, 'uniform', 'anod_hard_groove, half on each of two faces'), gain=-1)
    add('Warm shell grows (0 to 35 °C more)', 0, expansion(lug - seat, 'PET-CF up', (0, 35)), gain=-1)
    add('Moisture, shell grows in height', 0, 'print_water_up', length=lug - seat, gain=-1, share='water')
    # arm side: the same floor of the seat, bearing, collar, bed of the lever plate
    add('Rear bearing 688, width', 5.0, 'bearing_width', share='rear 688')
    add('Rear bearing not fully home', 0, HOME, share='rear home')
    add('Rear bearing, play along the axis', 0, (.0125, .0415, 'uniform', 'bearing_play_axial, half'), gain=-1)
    add('Arm, collar to the bed of the plate', BEDLEN, q['xy'], share='arm size')
    add('Arm, shrinkage', 0, q['scale'], length=BEDLEN, share='arm')
    add('Moisture, arm grows', 0, 'print_water_flat', length=BEDLEN, share='water')
    if what != 'plate':
        add('Cam, depth of the groove', v['front'] - v['floor'], 'cnc_m_6')
    if what == 'roller':
        add('Two shims', 1.0, (-.1, 0, 'uniform', 'shim_0_5, two of them'), gain=-1)
        add('Roller 695, width', 4.0, 'bearing_width', gain=-1)
        add('Roller, play along the axis', 0, (.0125, .0415, 'uniform', 'bearing_play_axial, half'), gain=-1)
    elif what == 'pin' and v['out'] is None:                              # gauge at the front: the length of the pin goes to the rear end
        add('Lever plate, thickness', P.LEV_Y[1] - P.LEV_Y[0], 'cnc_m_6')
        add('Pin 5 x 10 stands out in front', 1.0, 'print_xy_tuned')
        add('Pin 5 x 10, length', 10.0, q['pin'], gain=-1)
    elif what == 'pin':
        add('Pin 5 x 10 stands out at the rear', v['out'], 'print_xy_tuned', gain=-1)
    return over_the_way(st, closed=done == 'closed') if done else st


def with_shim_rule(st, q, v, limit):
    """the check of step 7, hand closed: arm to the rear, less than limit between lever plate and cam = take one of the two shims off"""
    full, plate = axial(Stack('a'), q, v, 'roller', done=False), axial(Stack('b'), q, v, 'plate', done=False)
    gain, front = {c.name: c.gain for c in full.items}, [c.name for c in plate.items]
    for c in full.items:
        st.items.append(type(c)(**{**vars(c), 'gain': 1.0}))
    leaning(st)
    st.add('Feeler gauge', 0, (-.05, .05, 'uniform', OURS + 'how well one feels it'))

    def f(d):
        way = lean(d)
        off = sum(gain[n] * d[n] for n in front) + way[0] + d['Feeler gauge'] < limit
        return sum(g * d[n] for n, g in gain.items()) + way.min(0) + .5 * off
    return st.chain(f)


HOME = (0, .05, 'uniform', OURS + 'glue or a chip under the ring')
BEDLEN = P.LEV_Y[0] - (P.ARM_B - P.COLLAR)


def endplay(st, q, v, gain=1):
    h1 = h2 = floor_of(v)
    for n, x, t, g, k in (('Back shell, seat to parting line', H(18.4) - h1, 'print_height_tall', 1, {}), ('Front shell, seat to parting line', 17.6 - h2, 'print_height_tuned', 1, {}),
                          ('Rear 688, width', 5.0, 'bearing_width', -1, dict(share='rear 688')), ('Front 688, width', 5.0, 'bearing_width', -1, {}),
                          ('Both 688, play along the axis', 0, (.025, .083, 'uniform', 'bearing_play_axial'), 1, {}), ('Rear 688 not fully home', 0, HOME, -1, dict(share='rear home')), ('Front 688 not fully home', 0, HOME, -1, {}),
                          ('Arm, rear collar to the bed', BEDLEN, q['xy'], -1, dict(share='arm size')), ('Arm shrinks', 0, q['scale'], -1, dict(length=BEDLEN, share='arm')),
                          ('Lever plate, thickness', 4.0, 'cnc_m_6', -1, {}), ('Cover on the plate, over all', 2.2, q['xy'], -1, {})):
        st.add(n, x, t, gain=gain * g, **k)
    return st


def spring_items(st, o, q, sign=1.0):
    """distance of the two flange seats of a cartridge; the errors along the line of the spring"""
    th = P.theta(o)
    a, b, l = P.spring_line(th)
    a, b = a / l, b / l
    u, v = P.dirs(th)
    st.add('Seat to seat', l, (0, 1e-6, 'uniform', 'params.py, spring_line'), gain=sign)
    st.add('Shelf of the inner arm', 0, q['xy'], gain=sign * b)
    st.add('Inner arm, shrinkage', 0, q['scale'], length=P.SPR_IN[1], gain=sign * b)
    st.add('Shelf of the outer arm', 0, q['xy'], gain=-sign * b)
    d = (a * u[0] + b * v[0], a * u[1] + b * v[1])
    for c, k in zip('xz', d):
        st.add(f'Distance of the two pivots {c}', 0, 'print_pos', gain=-sign * k)
    return st


def seat_to_seat_force(name, need, o, q, kind):
    """force without power at one pad, or torque to open"""
    st = Stack(name, need=need, unit='N' if kind != 'torque' else 'N m')
    st.add('Rate', 0, 'spring_rate', length=1.0, unit=None)
    st.add('Free length', P.SPR['free'], 'spring_length', unit='mm')
    st.add('Seat to seat with shelves', 0, (-.3, .3, 'normal', 'calculated from the stack of the shelves'), unit='mm')
    st.add('Flanges', 0, (-.21, .21, 'normal', '2 x print_height_tuned, root sum square'), unit='mm')
    st.add('Drag of the motor', 0, (.05, .15, 'normal', 'CubeMars: 0.1 N m, spread ' + OURS + 'half to one and a half'), unit='N m')
    lam = P.spring_pad(o) / P.spring_force(P.theta(o))
    ln, r = P.spring_len(P.theta(o)), P.rate(o)

    def f(d):
        F = P.SPR['k'] * (1 + d['Rate']) * (d['Free length'] - ln - d['Seat to seat with shelves'] + d['Flanges'])
        if kind == 'force':
            return F
        pad = F * lam
        return pad * r / 1000 / P.EFF + d['Drag of the motor'] if kind == 'torque' else pad - d['Drag of the motor'] * 1000 / r
    return st.chain(f)


def all_stacks(raw=False):
    q, t = rows(raw), []
    add = lambda s: t.append(s) or s
    # 1 roller in the groove
    s = add(Stack('Roller in the groove, play left', need=(.01, .12)))
    s.add('Groove as milled', 13.10, 'cam_groove_milled'); s.add('Hard layer', 0, q['anod']); s.add('Roller 695ZZ, outside', 13.0, 'bearing_od', gain=-1)
    s.items[-1].gain = 1.0
    # slopes across the groove in mm on the 4 mm of the roller. They have a direction, so they do not simply add up
    s.add('Hole of the pin not square', 0, (0, .03, 'uniform', 'drawing: 0.03 on the 4 mm of the plate')); s.add('Direction of it', 0, (0, 360, 'uniform', 'anywhere'), unit='deg')
    s.add('Pin leans in its glue gap', 0, (-.045, .045, 'normal', 'pin g6 in +0.01/+0.03: gap up to 0.042 on the 3.2 mm between the chamfers'))
    s.add('Pivot axis leans', 0, (-.21 * 4 / 64.2, .21 * 4 / 64.2, 'normal', 'front against rear bearing, see the gaps along y'))
    s.add('Motor plate leans', 0, (-.012, .012, 'normal', 'print_height_own of the lugs over 60 mm'))
    s.add('Turning face wobbles', 0, (-.022, .022, 'uniform', 'motor_runout, 0.1 at radius 18'))
    s.add('Lever plate leans', 0, (-.010, .010, 'normal', 'print_skew, bed of the plate'))
    s.add('Groove wall not square', 0, (0, .05, 'skewed', 'drawing: 0.05, usual value ' + OURS + '0.012', .012))
    s.add('Bearing may lean without force', 0, (2, 10, 'uniform', '2 to 10 minutes of arc for a deep groove ball bearing, SKF data at https://www.coolenbearings.com/skf/ball-bearings/deep-groove/skf-deep-groove-ball-bearing-specifications'), unit='arcmin')

    def rolls(d):
        t = d['Hole of the pin not square'] * np.cos(np.radians(d['Direction of it'])) + d['Pin leans in its glue gap'] + d['Pivot axis leans'] + d['Motor plate leans'] + d['Turning face wobbles'] + d['Lever plate leans']
        lost = np.maximum(np.abs(t) - 4 * np.radians(d['Bearing may lean without force'] / 60), 0) * .9        # 3.6 of the 4 mm touch, the rest is round
        return d['Groove as milled'] + d['Hard layer'] - d['Roller 695ZZ, outside'] - lost - .87 * d['Groove wall not square']
    s.chain(rolls)
    s = add(Stack('Roller in the groove of the printed trial cam', need=(0, None)))
    s.add('Groove as printed', P.TRIAL_W, q['slot']); s.add('Roller 695ZZ, outside', 13.0, 'bearing_od', gain=-1)
    s.add('Roller pin not square', 0, (0, .03, 'uniform', 'drawing: 0.03 on the 4 mm of the plate'), gain=-1)
    # 2 opening and middle
    for o in (0, 70, 134):
        s = fill(add(Stack(f'Middle between the knuckles off, {o} mm open', need=(-1, 1))), q, (.5, -.5), o, only=lambda n: not n.startswith(PADS))
    fill(add(Stack('Right knuckle minus left knuckle, as step 7 asks, 0 mm open', need=(-1, 1))), q, (1, -1), 0, only=lambda n: not n.startswith(PADS))
    for o in (70, 140):
        fill(add(Stack(f'Error of the opening at {o} mm', need=(-2, 2))), q, (1, 1), o)
    # 3 closed stop
    g = {s_: groove_at(-2.7, s_) for s_ in (1, -1)}
    fs = P.PHI_MIN + math.degrees((P.RUBBER - (P.GROOVE_W / 2 - P.ROLL_R)) / g[1]['speed'])
    s = add(Stack('Pads meet before the closed stop, way left', need=(0, None)))
    s.add('Drawn way', -P.opening(fs), (0, 1e-6, 'uniform', 'params.py'))
    mm = P.rate(-2.7) / g[1]['speed']
    s.add('Rubber strip', 0, 'neoprene_1_6', gain=-mm)
    s.add('Glue under the strip', 0, 'glue_film', gain=-mm)
    s.add('Places along the groove', 0, (-.25, .25, 'normal', 'calculated from the same errors'), gain=mm)
    fill(s, q, (-1, -1), 0)
    s = add(Stack('Homing: pads meet near zero', need=(-5, 5)))
    fill(s, q, (-1, -1), 0)
    s.add('Rubber at the open stop', 0, 'neoprene_1_6', gain=P.rate(0) / 10.84)
    # 4 parking: angle left between the resting place and the end of the round part
    r = groove_at(140.0, 1)['r']
    s = add(Stack('Parking: way left on the round part', need=(0, None), unit='deg'))
    for S in 'RL':
        s.add('Strip ' + S, P.RUBBER, 'neoprene_1_6', share='strip', unit='mm'); s.add('Own error of the strip ' + S, 0, (-.1, .1, 'normal', OURS + 'two pieces of one strip'), unit='mm')
        s.add('Glue ' + S, 0, 'glue_film', unit='mm'); s.add('Along the groove ' + S, 0, (-.30, .30, 'normal', 'calculated: ' + 'places of cam, pivots and lever'), unit='mm')
    s.add('Homing squeezes the rubber', 0, (0, .15, 'uniform', OURS + '0.28 N m on 10.8 mm, rubber 60 Shore A'), unit='mm')
    stop0, ground = round(P.PHI_MAX - math.degrees(P.RUBBER / r), 1), .05
    park = P.PHI + 3.0

    def parked(d):
        f = {S: P.PHI_MAX - np.degrees((d['Strip ' + S] + d['Own error of the strip ' + S] + d['Glue ' + S] - ground - d['Along the groove ' + S]) / r) for S in 'RL'}
        stop = np.minimum(f['R'], f['L']) + np.degrees(d['Homing squeezes the rubber'] / r)
        real = park + stop - stop0
        return np.minimum(real - np.degrees(d['Along the groove R'] / r), real - np.degrees(d['Along the groove L'] / r)) - P.PHI
    s.chain(parked)
    s = add(Stack('Parked: torque of the springs on a cam off its middle', need=(None, .10), unit='N m'))
    s.add_position('Run-out of the motor', .2, 'motor_runout 0.2'); s.add_position('Boss in the recess', .24 if raw else .12, 'half of the play')
    s.add('Groove not round to dia 14.9', 0, 'cnc_pos')
    ga, th = {k: groove_at(140.0, k)['arm'] for k in (1, -1)}, rad(P.theta(140))
    f140 = P.spring_pad(140) * P.R * cos(th) / min(ga.values())            # force of the roller on the wall
    s.chain(lambda d: 2 * f140 * (np.hypot(d['Run-out of the motor x'] + d['Boss in the recess x'], d['Run-out of the motor y'] + d['Boss in the recess y']) + np.abs(d['Groove not round to dia 14.9'])) / 1000)
    # 5 along y
    for v in (OLD, NEW):
        axial(add(Stack(f"Lever plate over the cam, arm at the rear, {v['word']}", need=(0, None))), q, v, 'plate')
        axial(add(Stack(f"Roller over the floor of the groove, arm at the rear, {v['word']}", need=(0, None))), q, v, 'roller')
        axial(add(Stack(f"Pin 5 x 10 over the floor of the groove, arm at the rear, {v['word']}", need=(0, None))), q, v, 'pin')
    for v in (OLD, NEW):
        with_shim_rule(add(Stack(f"Roller over the floor of the groove, one shim off below {RULE:g}, {v['word']}", need=(0, None))), q, v, RULE)
    s = add(Stack('Front end of the pin 5 x 10 to the front shell, arm at the front, with the changes', need=(0, None)))
    s.add('Cover and collar over the plate', 2.2, q['xy']); s.add('Front shell, inside face over the bearing seat', floor_of(NEW) - 6.5, 'print_height_own'); s.add('Half a layer', 0, (-.1, .1, 'uniform', '6.5 is no whole number of layers')); s.add('Front 688, width', 5.0, 'bearing_width'); s.add('Front 688, play along the axis', 0, (.0125, .0415, 'uniform', 'bearing_play_axial, half'), gain=-1)
    s.add('Front bearing not fully home', 0, HOME); s.add('Pin 5 x 10, length', 10.0, q['pin'], gain=-1); s.add('Pin stands out at the rear', NEW['out'], 'print_xy_tuned'); s.add('Lever plate, thickness', 4.0, 'cnc_m_6')
    for v in (OLD, NEW):
        endplay(add(Stack(f"End play of the inner arm, {v['word']}", need=(0, None))), q, v)
    s = add(Stack('Width of the roller in the groove, arm at the front, with the changes', need=(2.5, None)))
    axial(s, q, NEW, 'plate', -1, done=False)
    endplay(s, q, NEW, -1)
    s.add('Two shims', 1.0, (-.1, 0, 'uniform', 'shim_0_5, two of them')); s.add('Roller 695, width', 4.0, 'bearing_width')
    over_the_way(s, -1)
    s = add(Stack('Cam over the heads of the motor screws', need=(.3, None)))
    s.add('Turning face over the fixed ring', P.YM - P.YR, 'motor_small'); s.add('Cam, boss over its rear face', P.CAM_Y[0] - P.YM, 'cnc_m_6'); s.add('Motor plate, thickness', P.MP_T, 'sheet_3', gain=-1)
    s.add('Heads stand out', .35, (-.15, .15, 'normal', 'bom/fit/link.csv row 16: cone cut by hand'), gain=-1); s.add('Turning face wobbles', 0, (0, .1, 'uniform', 'motor_runout, half, at radius 18'), gain=-23.75 / 18)
    for arch, v in ((8.05, OLD), (7.65, NEW)):
        s = add(Stack(f"Lever plate over the soft rim guard, arm at the rear, {v['word']}", need=(0, None)))
        s.add('Rear 688, width', 5.0, 'bearing_width'); s.add('Rear 688, play along the axis', 0, (.0125, .0415, 'uniform', 'bearing_play_axial, half'), gain=-1); s.add('Arm, collar to the bed of the plate', BEDLEN, q['xy']); s.add('Arm, shrinkage', 0, q['scale'], length=BEDLEN)
        s.add('Back shell, crown over the bearing seat', 50.4 - floor_of(v), 'print_height_tall', gain=-1); s.add('Rim guard, rear to front of the arch', layer_steps(arch, .2).printed, 'tpu_all', gain=-1); s.add('Rim guard slides to the front', 0, (0, .45, 'uniform', 'room 10.0 for a guard of 9.55, params_body.py'), gain=-1)
    # 6 cam to board
    s = add(Stack('Edge of the cam over the board', need=(.1, None)))
    s.add('Motor axis over the ledge', P.MZ - 11.4, 'print_xy_raw' if raw else 'print_xy_total_tuned'); s.add('Back shell, shrinkage', 0, q['scale'], length=P.MZ - 11.4)
    for i in (1, 2, 3):
        s.add(f'Insert {i}', 0, 'insert_pos', gain=1 / 3); s.add(f'Hole in the ear {i}', 0, 'laser_pos', gain=1 / 3); s.add(f'Cone in the ear {i}', 0, CSK, gain=1 / 3)
    s.add('Run-out of the motor', 0, (-.1, .1, 'uniform', 'motor_runout, half')); s.add('Boss in the recess', 0, q['boss'])
    s.add('Cam, radius', P.CAM_R, (-.15, .15, 'normal', 'cnc_m_120, half'), gain=-1); s.add('Hard layer', 0, (.02, .03, 'uniform', 'anod_hard_groove, half'), gain=-1)
    s.add('Ribs under the board', .2, (-.1, .05, 'uniform', OURS + 'the ribs are pressed'), gain=-1)
    s.add('Board, thickness', 1.6, 'pcb_thickness', gain=-1)
    s.add('Board bent up or down', 0, (-.53, .53, 'normal', '0.75 % of 70 mm, https://jlcpcb.com/blog/prevent-pcb-warping (search text)'), gain=-1)
    s = add(Stack('Edge of the cam to the shells and the rim guard', need=(.1, None)))
    s.add('Room in the shells, radius', 45.5, (-.1, .1, 'normal', 'print_xy_total_tuned, half')); s.add('Shells, shrinkage', 0, q['scale'], length=45.5); s.add('Cam, radius', P.CAM_R, (-.15, .15, 'normal', 'cnc_m_120, half'), gain=-1)
    for i in (1, 2, 3):
        s.add(f'Lug hole {i}', 0, 'print_pos', gain=1 / 3); s.add(f'Insert {i}', 0, 'insert_pos', gain=1 / 3); s.add(f'Hole in the ear {i}', 0, 'laser_pos', gain=1 / 3); s.add(f'Cone in the ear {i}', 0, CSK, gain=1 / 3)
        s.add(f'Motor hole in the plate {i}', 0, 'laser_pos', gain=1 / 3); s.add(f'Hole of the motor {i}', 0, 'motor_small', gain=1 / 3); s.add(f'Cone at the motor {i}', 0, CSK, gain=1 / 3)
    s.add('Run-out of the motor', 0, (0, .1, 'uniform', 'motor_runout, half, it turns to every side'), gain=-1); s.add('Boss in the recess', 0, (0, .12 if raw else .06, 'uniform', 'half of the play, it turns to every side'), gain=-1)
    s.add('Front shell against the back shell', 0, (-.14, .14, 'normal', 'print_pos of posts and sockets, root sum square'))
    # 7 play of one fingertip when no spring presses, both ways added
    for o in (0, 70, 130):
        s = add(Stack(f'Play of one fingertip without spring force, {o} mm', need=(None, .6)))
        a = min(groove_at(o, k)['arm'] for k in (1, -1))
        s.add('Play in the groove', .083, (-.045, .035, 'normal', 'groove 13.10 +0.05/0, hard layer, bearing'), gain=P.R * cos(rad(P.theta(o))) / a)
        s.add('Gearbox of the motor', 0, 'motor_backlash', gain=rad(1) * P.rate(o) / 2)
        for n, k in (('pivot of the inner arm', 1.7), ('pivot of the outer arm', 1.0), ('tip pin of the inner arm', 1.7), ('tip pin of the outer arm', 1.0)):
            s.add('Bearings, ' + n, 0, 'bearing_play', gain=k)
    # 8 spring cartridge
    s = spring_items(add(Stack('Spring at 140 mm, way left to the shortest length the maker allows', need=(0, None))), 140, q)
    s.add('Two flanges', 6.0, (-.21, .21, 'normal', '2 x print_height_tuned'), gain=-1); s.add('Free length', 101.6, 'spring_length', gain=-1); s.add('Largest way (182 N / 2.802 N/mm)', 182 / P.SPR['k'], (0, 1e-6, 'uniform', 'McMaster 9657K517'))
    s = spring_items(add(Stack('Spring at 140 mm, way left until it is solid', need=(0, None))), 140, q)
    s.add('Two flanges', 6.0, (-.21, .21, 'normal', '2 x print_height_tuned'), gain=-1); s.add('Solid length', 32.3, (-1.22, 1.22, 'normal', OURS + 'half a wire of 2.44 for the ends'), gain=-1)
    s = spring_items(add(Stack('Post over the end of its slot, 140 mm', need=(.2, None))), 140, q)
    s.add('Post, length', 42.0, 'print_height_tall', gain=-1); s.add('Slot in the tube, lower end', 4.1, 'print_height_tuned', gain=-1); s.add('Half a layer', 0, (-.1, .1, 'uniform', '4.1 is no whole number of layers'), gain=-1)
    s = spring_items(add(Stack('Lugs before the outer end of the slot, worn pads (-2.5 mm)', need=(.2, None))), -2.5, q, -1)
    s.add('Slot in the tube, upper end', 30.0, 'print_height_tall'); s.add('Roof of the slot hangs down', 0, (0, .2, 'uniform', OURS + 'short bridge'), gain=-1); s.add('Post, lugs over its seat', 37.5, 'print_height_tall'); s.add('Half a layer', 0, (-.1, .1, 'uniform', '37.5 is no whole number of layers'))
    s = spring_items(add(Stack('Unlocking at 78 mm open, place in the window', need=(0, 2.0))), 78, q)
    dl = (P.spring_line(P.theta(79))[2] - P.spring_line(P.theta(77))[2]) / 2
    s.add('Block and knuckles', 0, (-.3, .3, 'normal', 'block +/-0.15, two knuckle faces +/-0.15'), gain=dl)
    s.add('Window begins', 54.6, (0, 1e-6, 'uniform', 'parts_arm.py TURN_L'), gain=-1); s.add('Heights in post and tube', 0, (-.2, .3, 'normal', 'print_height_tall and tuned together'), gain=-1)
    s = add(Stack('Locking in the vise, air above the lugs', need=(.05, None)))
    s.add('Way in the tube', 5.0, 'print_height_own'); s.add('Roof hangs down', 0, (0, .2, 'uniform', OURS + 'short bridge'), gain=-1); s.add('Lugs of the post', 4.5, 'print_height_own', gain=-1); s.add('Half a layer', 0, (-.1, .1, 'uniform', '37.5 is no whole number of layers'), gain=-1)
    s = add(Stack('Lock: depth of the notch that holds the lugs', need=(.8, None)))
    s.add('Notch over the way to WORK', 1.7, 'print_height_own'); s.add('Half a layer', 0, (-.1, .1, 'uniform', '19.1 is no whole number of layers')); s.add('Roof hangs down', 0, (0, .2, 'uniform', OURS + 'short bridge'), gain=-1)
    add(seat_to_seat_force('Grip without power, closed', (21.3, None), 0, q, 'pad'))
    add(seat_to_seat_force('Grip without power, 134 mm', (21.3, None), 134, q, 'pad'))
    o = max(range(0, 140), key=lambda k: P.spring_pad(k) * P.rate(k))
    add(seat_to_seat_force(f'Torque to open against the springs, {o} mm', (None, 2.43), o, q, 'torque'))
    return t


# ================================================================ pictures and page
INK, GREY, BLUE, RED = '#191919', '#666666', '#257de0', '#dc3c3d'


def groove_picture(data, path):
    """air behind plate, roller and pin, as drawn and with the changes"""
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    rows_ = [('Lever plate over the cam', 'Lever plate over the cam, arm at the rear, '), ('Roller over the groove floor', 'Roller over the floor of the groove, arm at the rear, '), ('Pin end over the groove floor', 'Pin 5 x 10 over the floor of the groove, arm at the rear, ')]
    fig = Figure(figsize=(10, 6.6), facecolor='white')
    FigureCanvasAgg(fig)
    edges = np.arange(-1.0, 1.4001, .04)
    mid = (edges[1:] + edges[:-1]) / 2
    for i, (word, key) in enumerate(rows_):
        for j, v in enumerate((OLD, NEW)):
            r = data[key + v['word']].result
            ax = fig.add_axes([.06 + .48 * j, .665 - .275 * i, .42, .155])
            h, _ = np.histogram(r.values, edges)
            ax.bar(mid, h, .04, color=np.where(mid < 0, RED, BLUE), edgecolor='white', linewidth=.4)
            ax.axvline(0, color=INK, lw=1.4)
            ax.set_xlim(-1, 1.4); ax.set_yticks([])
            for s in ('left', 'right', 'top'):
                ax.spines[s].set_visible(False)
            ax.spines['bottom'].set_color('#c4c4c4'); ax.tick_params(colors=GREY, labelsize=9)
            ax.set_title(f'{word}: {pc(r.outside)} touch', loc='left', fontsize=10.5, color=INK)
            if i == 2:
                ax.set_xlabel('Air in mm, arm pushed to the rear. Below 0 (red) it rubs', color=GREY, fontsize=9.5)
    fig.text(.06, .955, 'Cam 0.2 thinner, groove 0.3 lower, seats 0.15 shallower, pin set by its rear end', fontsize=13.5, fontweight='bold', color=INK)
    fig.text(.06, .905, 'As drawn', fontsize=11.5, color=GREY); fig.text(.54, .905, 'With the changes', fontsize=11.5, color=GREY)
    fig.text(.06, .012, 'Calculated for parts after the coupon, both shims in, worst place of the way. Higher bar = more arms', fontsize=9, color=GREY)
    fig.savefig(path, dpi=120)


def share_picture(stacks, path):
    """who makes the error: the four biggest of some stacks"""
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    fig = Figure(figsize=(10, .9 + 1.5 * len(stacks)), facecolor='white')
    FigureCanvasAgg(fig)
    n = len(stacks)
    top = .9 / (.9 + 1.5 * n)
    for i, (word, s) in enumerate(stacks):
        g = grouped(s)[:4][::-1]
        ax = fig.add_axes([.42, 1 - top * .75 - (1 - top) * (i + .86) / n, .52, (1 - top) * .62 / n])
        ax.barh([k for k, _ in g], [p for _, p in g], color=BLUE, height=.68)
        for y, (_, p) in enumerate(g):
            ax.text(p + 1, y, f'{p:.0f} %', va='center', fontsize=9, color=INK)
        ax.set_xlim(0, 100); ax.set_xticks([]); ax.tick_params(colors=INK, labelsize=9, length=0)
        for s_ in ('right', 'top', 'bottom'):
            ax.spines[s_].set_visible(False)
        ax.spines['left'].set_color('#c4c4c4')
        ax.set_title(word, loc='left', fontsize=10.5, color=INK, fontweight='bold')
    fig.text(.03, 1 - top * .38, 'Which size makes the most scatter (calculated, parts after the coupon)', fontsize=13, fontweight='bold', color=INK)
    fig.savefig(path, dpi=120)


def pc(p):
    return 'under 0.01 %' if p < .01 else f'{p:.2g} %' if p < 10 else f'{p:.0f} %'


def span(r):
    k = 1 if r.unit in ('N', 'deg') else 2
    return f'{r.usual[0]:.{k}f} to {r.usual[1]:.{k}f}'


LOCKS = ('Unlocking at 78 mm open, place in the window', 'Locking in the vise, air above the lugs', 'Lock: depth of the notch that holds the lugs')


def page(data, path):
    D, W = ({s.name: s for s in data[k]} for k in ('tuned', 'raw'))
    t = D.__getitem__
    old, new = OLD['word'], NEW['word']
    pin, rol, pla = 'Pin 5 x 10 over the floor of the groove, arm at the rear, ', 'Roller over the floor of the groove, arm at the rear, ', 'Lever plate over the cam, arm at the rear, '
    rule = f'Roller over the floor of the groove, one shim off below {RULE:g}, '
    gua = 'Lever plate over the soft rim guard, arm at the rear, '
    out = lambda n, d=D: pc(d[n].result.outside)
    less = {v['word']: 100 * float((axial(Stack('c'), rows(False), v, 'plate', done='closed').result.values < RULE).mean()) for v in (OLD, NEW)}
    cam = [pc(axial(Stack(w, need=(0, None)), rows(False), dict(NEW, seat=OLD['seat']), w).result.outside) for w in ('plate', 'roller', 'pin')]
    end = [t('End play of the inner arm, ' + w).result.usual for w in (old, new)]
    diff = t('Right knuckle minus left knuckle, as step 7 asks, 0 mm open').result
    two = 100 * float((np.abs(diff.values) > 2).mean())
    grip = t('Grip without power, closed').result
    play, stop, park = t('Roller in the groove, play left').result, t('Pads meet before the closed stop, way left').result, t('Parking: way left on the round part').result
    tip = [t(f'Play of one fingertip without spring force, {o} mm').result for o in (0, 70, 130)]
    dist = groove_at(0, 1)
    L = ['# OLGA Link, the drive: do the parts fit together?', '',
         '> **Status: calculated.** Nothing is built and nothing is measured yet. Written by [link_drive.py](link_drive.py), do not edit by hand.', '',
         'This page adds up the errors of all parts between the motor and the fingertips: motor, motor plate, cam, rollers, lever plates, arms, stops and springs. How it works: [README.md](README.md#how-the-calculation-works). Limits and sources: [PROCESS.md](PROCESS.md).', '',
         f'**Result:** the drive works, but three things should change before the metal cam is ordered. The cam gets a little more room behind the rollers, the seats of the big bearings end on a full print layer, and the roller pin is set by its rear end. As drawn the rear end of the pin can touch the cam at {out(pin + old)} of the arms when the arm is pushed to the rear.', '',
         '## All gaps', '',
         'Usual = 99.7 % of all hands, with parts tuned on the coupon. "Outside" = share that misses the need. Gaps at a roller, pin, lever plate or arm count for one arm. A hand has two arms, so up to twice as many hands have at least one. Lengths in mm.', '',
         '| What | Need | As drawn | Usual | Worst case | Outside, printed without tuning | Outside, after the coupon | Verdict |', '|---|---|---|---|---|---|---|---|']
    for s in data['tuned']:
        r, u = s.result, '' if s.unit == 'mm' else ' ' + {'deg': '°'}.get(s.unit, s.unit)
        k = 1 if s.unit in ('N', 'deg') else 2
        a, b = s.need
        need = f'{a:g} or more' if b == math.inf else f'{b:g} or less' if a == -math.inf else f'{a:g} to {b:g}'
        L.append(f'| {s.name} | {need}{u} | {r.nominal:.{k}f} | {span(r)} | {r.worst[0]:.{k}f} to {r.worst[1]:.{k}f} | {pc(W[s.name].result.outside)} | {pc(r.outside)} | {r.verdict} |')
    L += ['', '"As drawn" already counts whole print layers and the arm pushed to the rear bearing. So it can differ from the CAD by some tenths.', '',
          '## What matters most', '',
          '### 1. The room behind roller and pin', '',
          f'The distance from cam to lever plate runs through the shell, the motor and the arm. All these errors add up to about {(D[pla + old].result.usual[1] - D[pla + old].result.usual[0]) / 2:.1f} mm up or down, but only 0.4 mm of air is drawn behind the roller.', '',
          f'- **Roller:** it touches the floor of the groove in {out(rol + old)} of the arms. The check in step 7 (take one shim off below {RULE:g} mm) repairs this: then {out(rule + old)} are left. But {less[old]:.0f} % of the arms would need it.',
          f'- **Pin:** the shim check does not help the pin. The gauge holds its front end, so the error of its length goes to the rear: {out(pin + old)} can touch. We count 0.25 mm up and down, as ISO 8734 allows for a pin 10 long. The maker of our pin states no figure.',
          f'- **With the changes:** plate {out(pla + new)}, roller {out(rol + new)} (after the shim check {out(rule + new)}), pin {out(pin + new)}. The shim check comes up at {less[new]:.0f} % of the arms.',
          '- **Whole way counted:** a turning face that wobbles moves the rim of the cam. The roller starts 36 mm beside the motor axis and ends at 11 mm, so the closed hand is the hardest place. Moisture in the plastic, inserts that stand a little proud and a pivot axis that leans are in the numbers too.',
          f'- **What the bearing seats do:** 5.05 deep prints 0.05 too deep, because the floor falls half way between two layers. 4.90 deep ends on a full layer, so the arm stands 0.2 mm further away from the cam. Without this change plate {cam[0]}, roller {cam[1]} and pin {cam[2]} would be left. The end play of the arm goes from {end[0][0]:.1f} to {end[0][1]:.1f} mm down to {end[1][0]:.1f} to {end[1][1]:.1f} mm. More on the page of the arms ([link_arms.md](link_arms.md)).',
          '- **Lever plate touches the cam:** no shim at the roller helps then. Lay one paper ring (0.1 mm) over the rear pin, between arm and rear bearing, before the front shell goes on.', '',
          '![Air behind lever plate, roller and pin](results/link_drive_groove.png)', '',
          '**The changes:**', '',
          '| Size | Now | New |', '|---|---|---|',
          f"| Front face of the cam (y) | {OLD['front']} | {NEW['front']} |", f"| Floor of the grooves (y) | {OLD['floor']} | {NEW['floor']} |",
          f"| Cam, over all from the boss to the front face | {OLD['front'] - P.YM:.1f} | {NEW['front'] - P.YM:.1f} |", f"| Depth of the groove | {OLD['front'] - OLD['floor']:.1f} | {NEW['front'] - NEW['floor']:.1f} |",
          f"| Seats of the four 688 bearings on each side, depth | {OLD['seat']:.2f} | {NEW['seat']:.2f} |", f"| Pin 5 x 10 | 1.0 out in front | {NEW['out']} out at the rear, on the side of the roller |", '| Front of the soft rim guard (y) | 22.5 | 22.1 |', '| Middle of the rubber strips (y) | 20.05 | 19.85 |', '',
          f'The lever plates pass over the soft rim guard. As drawn the guard can rub on a plate at {out(gua + old)} of the arms, with the changes at {out(gua + new)}. It is soft, so this only costs a little drag.', '',
          f'If the cam stays as it is, set the pin only 4.3 mm out at the rear. Then the pin touches in {pc(axial(Stack("p", need=(0, None)), rows(False), dict(OLD, out=4.3), "pin").result.outside)} of the arms, but the lever plate still touches the cam in {out(pla + old)}, and most arms need the shim off.', '',
          '### 2. The play of the roller', '',
          f'The roller has {play.usual[0]:.2f} to {play.usual[1]:.2f} mm of play in the groove. At {pc(play.outside)} of the rollers it is nearly zero or the roller jams at one place. The hard layer grows into the groove: 0.04 to 0.06 mm if the shop keeps to the ordered 0.050 mm layer. A shop that does not control it raises the share to {out("Roller in the groove, play left", W)}. Do not make the groove wider: the play is most of the {min(r.usual[0] for r in tip):.1f} to {max(r.usual[1] for r in tip):.1f} mm that a fingertip can move when no spring presses it. The motor gearbox (up to 18 arcmin) adds the rest. In normal work the springs take this play out.', '',
          '### 3. Left and right finger', '',
          f'Each arm has its own groove. So a cam that sits beside its place never jams, it only moves one finger more than the other. The gain is {P.R * cos(rad(P.theta(0))) / dist["arm"]:.1f}: 0.1 mm at the cam is about 0.3 mm at the fingertip. The difference between left and right is up to {diff.usual[1]:.1f} mm. The check "within 1 mm" in steps 7 and 9 would fail in {diff.outside:.0f} % of good hands, "differ by 2 mm at most" in {pc(two)}. Do the check at about half open: there a cam that is half a turn wrong shows a difference of 8 mm or more. Near closed and near open it shows much less.', '',
          '### 4. Stops, parking and springs', '',
          f'- The pads meet {stop.usual[0]:.1f} to {stop.usual[1]:.1f} mm before the closed stop would hold them. This is also the reserve for worn pads.',
          f'- Parked, the rollers stand {park.usual[0]:.1f} to {park.usual[1]:.1f} degrees inside the round end of the groove. The thickness of the rubber strips makes most of it. Below 0 the hand still stays open for about 2 degrees by friction (our estimate).',
          f'- The spring never goes solid, and at 140 mm it stays above the shortest length of its maker, also in the worst case. The three checks of the lock (turn, go in, hold) fail in {pc(max(t(n).result.outside for n in LOCKS))} of the hands.',
          f'- Grip without power, closed: {grip.usual[0]:.0f} to {grip.usual[1]:.0f} N after the friction of the motor. As drawn the springs push with {grip.nominal:.0f} N. The spring itself makes the scatter (rate 10 %, free length 2.5 mm).', '',
          '![Shares of the scatter](results/link_drive_shares.png)', '',
          '## What the builder has to do', '',
          '1. **Cam from the shop:** roll one 695ZZ bearing by hand through both grooves, over their whole length. It must not stick anywhere and must not rattle more than 0.1 mm. If it sticks, send the cam back.',
          f"2. **Roller pin:** set it with the new gauge. It stands {NEW['out']} mm out on the side of the roller, the front end may differ. Hold the gauge across the plate.",
          f'3. **Step 7:** push each arm to the rear. Less than {RULE:g} mm of air between lever plate and cam: take one of the two shims off.',
          '4. **Motor plate:** the three countersunk screws pull the plate to the inserts, so the gap round the motor cannot be corrected with them. So melt the inserts in straight and flush. Turn the plate off and look again if the gap differs by more than 0.3 mm.',
          '5. **Rubber strips:** measure them. All four must have the same thickness within 0.1 mm, and 1.2 to 2.0 mm is good.',
          '6. **Board:** look at the cam from the front when the board is in. Less than 0.3 mm of air over the middle of the board: push the board flat, it is bent.', '',
          '## What is not in the numbers', '',
          '- **Heat:** the shell may be 35 °C warmer than the room. Its height grows, and this is in the gaps behind the roller. The arms stay cooler.',
          '- **Creep:** the motor plate sits on brass inserts and the lever plate on steel sleeves. So the plastic does not carry the clamp force of these screws. A slow bend of the shells under the springs is not counted.',
          '- **Order of the shares:** a wobble counts with its worst place, so the shares of the errors are a guide only for the gaps along y.',
          '- **Wear** of pads and grooves, and the bending of the arms under load.', '']
    with open(path, 'w', encoding='utf8', newline='\n') as f:
        f.write('\n'.join(L))


def main():
    os.makedirs(OUT, exist_ok=True)
    data = {k: all_stacks(k == 'raw') for k in ('raw', 'tuned')}
    csv = []
    for k, ss in data.items():
        for s in ss:
            g = grouped(s)
            csv.append(dict(state='as printed' if k == 'raw' else 'after the coupon') | s.summary() | dict(mean=round(float(s.result.mean), 4), contributors='; '.join(f'{n} {p:.0f} %' for n, p in g[:4])))
    write_csv(os.path.join(OUT, 'link_drive.csv'), csv)
    D = {s.name: s for s in data['tuned']}
    groove_picture(D, os.path.join(OUT, 'link_drive_groove.png'))
    share_picture([('Pin over the floor of the groove, as drawn', D['Pin 5 x 10 over the floor of the groove, arm at the rear, as drawn']), ('Roller over the floor of the groove', D['Roller over the floor of the groove, arm at the rear, with the changes']),
                   ('Middle between the two knuckles, closed', D['Middle between the knuckles off, 0 mm open']), ('Opening at 70 mm', D['Error of the opening at 70 mm']), ('Grip without power', D['Grip without power, closed'])], os.path.join(OUT, 'link_drive_shares.png'))
    page(data, os.path.join(HERE, 'link_drive.md'))
    for r in csv:
        print(f"{r['state'][:5]:5} | {r['stack'][:88]:88} | need {r['need']:>12} | {r['nominal']:.3f} | worst {r['worst_lo']:.3f} {r['worst_hi']:.3f} | mean {r['mean']:.3f} | usual {r['usual_lo']:.3f} {r['usual_hi']:.3f} | out {r['outside_percent']:.2f} % | {r['verdict']} | {r['contributors']}")
    return data


if __name__ == '__main__':
    main()
