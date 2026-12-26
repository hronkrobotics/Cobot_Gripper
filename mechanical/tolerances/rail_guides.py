"""Tolerance stacks of OLGA Rail: rails, blocks, jaws, fingertips. Calculated, nothing is built or measured.

    python rail_guides.py        writes results/rail_guides.csv (all stacks), results/rail_guides_sizes.csv (every size), results/rail_guides_*.png and rail_guides.md

Three states of every hand:
    A  as printed       no coupon, no check, drawings as they are
    B  our pages today  coupon, ruler, foil, trial, all as BUILD.md asks today. CAD with the closed stop at -71.10
    C  with changes     B and the changes in the list ALL below, explained in rail_guides.md
The gear: BUILD.md step 9 tightens the motor plate while the springs hold both jaws on their rubber stops. So the gear rolls to the place where both jaws stand on their stops (as far as 0.3 of play allow).
State B+fixed = plate tightened anywhere in its play, B+level = pushed until both jaws stand equally far out. Both are only there to compare.
World frame of rail/params.py: x opening, y front, z to the fingertips. Error = real minus drawn. Right jaw, the left one is the same turned round."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RAIL = os.environ.get('OLGA_RAIL') or os.path.join(os.path.dirname(HERE), 'rail')          # OLGA_RAIL = another copy of the folder rail/
sys.path[:0] = [HERE, RAIL]
import numpy as np                                        # noqa: E402
import params as D                                        # noqa: E402
import params_body as B                                   # noqa: E402
from stack import Stack, layer_steps, process, write_csv  # noqa: E402

OUT = os.path.join(HERE, 'results')
STATES = dict(A='as printed', B='our pages today', C='with the changes')
# the changes, each one can be tried alone: state 'B+stop' is B with one change
ALL = ('stop', 'corner', 'groove', 'holes', 'shims', 'racks', 'deck', 'ruler')
on = lambda k, what: k == 'C' and what in ALL or what in k.split('+')[1:]

# ---------------------------------------------------------------- sizes that do not stand in params.py
BLOCK_L, BLOCK_LC = 28.9, 29.9          # length of the block, HIWIN and the longest clone: common/bought_motion.py line 74
STEEL_L = 18.9                          # its steel part, same line
RAIL_W, RAIL_H, RAIL_HOLE, M3 = 9.0, 6.5, 3.5, 2.92       # bought_motion.py line 69; M3 2.87 to 2.98, bom/fit/rail.csv row 19
KEY = 5.9                               # key of the finger, common/fingers.py KEY_W, slot 6.05
PAD_T, FOOT = 2.0, 34.0                 # pad, length of the finger foot (x 2 to 36), common/fingers.py
TIP, MID = 62.0, 31.0                   # height of the tip and of the middle of the pad above the seat
STOP_X = {'old': -70.75, 'B': -71.10}   # face of the closed stop: until now, and after the small revision (rail/params.py line 105)
STOP_C = D.JAW_X[0] - 0.80              # what counts is this distance: 0.80 of air between rubber and jaw when the pads touch
stop_x = lambda k: STOP_C if on(k, 'stop') else STOP_X['B']
wall_x = lambda k: D.END_IN - .10 - (D.END_PAD if on(k, 'stop') else 0)      # the rubber is glued on here, 0.10 of glue. The wall is 2.2 thicker now, so the rubber is 2.0 thick: 10 whole layers. Before: 4.3
SQUEEZED = {True: (-.12, .03), False: (-.25, .05)}                         # how far 95 N of the motor and 22 N of the springs press the rubber (41 mm2 of TPU, rail/calc.py motion()): 2.0 thick, 4.3 thick
squeezed = lambda k: (SQUEEZED[on(k, 'stop')][0], (-SQUEEZED[on(k, 'stop')][1], SQUEEZED[on(k, 'stop')][1], 'uniform', EST + '95 N of the motor and 22 N of the springs on 41 mm2 of TPU, rail/calc.py motion()'))
CORNER_B = -72.2                        # rail/params_body.py CORNER_X before the change
CORNER_C = -72.8                        # thick corner of the closed end wall, 0.6 farther out
DROP = 0.21 / 50                        # mm per N: how far a jaw runs on after the pads touch, rail/calc.py line "50 N grip"
GRIP = 80.0                             # N at the pads, closed, 1.5 N m, rail/calc.py table PAD FORCE
SPR_CLOSED = 21.8                       # N, springs of one jaw, closed (motion.json)
MU = 0.004                              # friction of ball guides, HIWIN technical information, chapter friction (search text)
WIPER = 1.5                             # N per jaw, rail/calc.py line 22, assumed there
C0, M0 = 2550.0, 7.35                   # static load N, pitch moment N m of one MGN9C (HIWIN catalogue)

EST = 'our estimate: '
n_ = lambda a, s: (-a, a, 'normal', s)
u_ = lambda a, s: (-a, a, 'uniform', s)
raw = lambda k: k == 'A'
row = lambda a, k: a + ('_raw' if raw(k) else '_tuned')
scale = lambda k: 'print_scale_raw' if raw(k) else 'print_scale_measured' if 'bar' in k else 'print_scale_tuned'
# place of one milled hole or group against its datum, one direction. Drawing today: only ISO 2768-m
HOLE_B = n_(.14, 'drawing: only ISO 2768-m, +/-0.2 between two holes, so 0.14 for one')
HOLE_C = n_(.07, 'with the new note +/-0.1 between two holes, so 0.07 for one')
ROWS = n_(.10, 'with the new note: middle of the holes A 11.1 +/-0.1 below the finger seat')
LONG = 'cnc_m_120'                      # 30 to 120 long without its own tolerance: +/-0.3
FULL, MIDDLE, CLONE = 'Closed stop, room for the full grip of 80 N', 'Middle of the closed fingers against the body', 'The same with a block of 29.9'
PLAY_G = .30                            # the motor plate can move this much each way on its screws, rail/DESIGN.md
PICK = {}                               # name -> {state: Stack}


def whole(t, layer=.2):
    """height in whole layers. Exactly half a layer goes up in our slicer (a stop of 4.3 came out as 4.4)"""
    return math.floor(t / layer + .5 + 1e-6) * layer


def rack_play(k):
    """place of the jaw against its rack, plus = jaw farther out. Pushed: both racks toward the far, thin end of the jaw before the screws are tight"""
    return (.24, u_(.05, 'rack pushed against its screws, hole 3.5 on M3 2.92')) if on(k, 'racks') else (0, u_(.29, 'hole 3.5 on M3 2.92'))


def stack(name, k, need, unit='mm', n=100000):
    s = Stack(f'{name}, {STATES.get(k, k)}', need, unit, samples=n)
    PICK.setdefault(name, {})[k] = s
    return s


# ================================================================ 1. the rail in its shell
def rail_fit(k):
    """eight screws and both rail ends. The rail may move along x until a screw touches its hole"""
    xs, a = np.array(D.RAIL_HOLES), RAIL_HOLE / 2 - M3 / 2
    longer = .8 if on(k, 'groove') else 0                 # groove 0.8 longer at the end with the window, the longer end of the rail goes there
    gauge = on(k, 'gauge')                                # the rail itself is the gauge for the inserts

    def fill(s):
        for i, x in enumerate(xs):
            if not gauge:
                s.add(f'hole {i + 1} in the shell', 0, 'print_pos').add(f'insert {i + 1}', 0, 'insert_pos')
            else:
                s.add(f'insert {i + 1}', 0, n_(.05, EST + 'melted in through the rail as a gauge'))
        s.add('shrinkage of the shell, %', 0, tuple(process(scale(k)))[:4], share='scale', unit='%')
        for w in ('left', 'right'):
            s.add(f'{w} end wall', D.END_IN + (longer if w == 'right' else 0), row('print_face', k), gain=1)       # right = the end with the window
        s.add('rail length', D.RAIL_L, n_(.5, 'not stated by the seller. BUILD.md accepts 149.5 to 150.5') if raw(k) else n_(.5, 'BUILD.md accepts 149.5 to 150.5'))
        s.add('first hole of the rail', 5.0, 'rail_first_hole' if raw(k) or on(k, 'groove') else u_(.2, 'BUILD.md accepts 4.8 to 5.2'))

    def solve(d):
        q = d['shrinkage of the shell, %'] / 100
        e = np.stack([d[f'insert {i + 1}'] + (0 if gauge else .7071 * d[f'hole {i + 1} in the shell'] + q * x) for i, x in enumerate(xs)])
        lo, hi = e.max(0) - a, e.min(0) + a               # window of the shift of the rail
        room = (hi - lo) / 2
        walls = 75.5 * q
        a1 = d['first hole of the rail']
        a2 = d['rail length'] - 140 - a1
        a1, a2 = (np.minimum(a1, a2), np.maximum(a1, a2)) if longer else (a1, a2)
        gl = d['left end wall'] + walls - 70 - a1         # print_face: plus = more plastic = less room
        gr = d['right end wall'] + walls - 70 - a2
        s = np.clip((gr - gl) / 2, np.minimum(lo, hi), np.maximum(lo, hi))
        return room, np.minimum(gl + s, gr - s)
    s1 = stack('All eight rail screws start', k, (0, None), n=100000)
    fill(s1)
    s1.chain(lambda d: solve(d)[0])
    s2 = stack('Rail end to the end wall', k, (0, None), n=100000)
    fill(s2)
    s2.chain(lambda d: solve(d)[1])


def seat(k):
    """printed seat against the flatness that HIWIN asks: 0.035 over 200, taken as proportional to the length"""
    for name, lim in (('Rail seat flat enough for HIWIN, no preload', .035 * 150 / 200), ('Rail seat flat enough for HIWIN, preload', .0175 * 150 / 200)):
        s = stack(name, k, (None, round(lim, 3)))
        s.add('seat, 150 long', 0, row('print_flat_150', k))


# ================================================================ 2. does a jaw run free? two blocks on one rail, one stiff jaw
def guide(k, kind, want, kblock=59e3, preload=0.0):
    """Two blocks, each four springs (two rows of balls, two ends) with play. The jaw is taken as stiff, so the load is the upper limit.
    want = 'drag' N per jaw, 'load' worst corner in percent of its static load, 'free' kind='hiwin': the errors that HIWIN itself allows"""
    ax, az = STEEL_L / math.sqrt(12), 4.6                 # even spring bed over the steel part; half distance of the ball rows from M0X / C0
    bed = 3500 / 5 * 9 * 20                               # N/mm, plastic behind the rail for 20 mm of length, rail/calc.py line 183 (assumed there)
    kc = 1 / (1 / kblock + 1 / bed) / 4
    EI, kb = 206000 * RAIL_W * RAIL_H ** 3 / 12, 3500 / 5 * 9
    shim = n_(.01, EST + 'change: the four shims of one block show the same thickness on a caliper') if on(k, 'shims') else 'shim_0_1'
    names = dict(drag='Drag of one jaw from errors and wipers', load='Most loaded corner of a block')
    tag = '' if not preload else ', rail with preload'
    s = stack(names[want] + tag, k, (None, 7.9) if want == 'drag' else (None, 50.0), 'N' if want == 'drag' else '%', n=20000)
    s.add('flatness of the seat, 150 long', 0, row('print_flat_150', k), unit='mm')
    for i in (1, 2, 3):
        s.add(f'form of the seat, {i} half waves', 0, u_(1, EST + 'the form of the error is not known'), unit='part')
    for b in (0, 1):
        s.add(f'seat lies askew at block {b + 1}', 0, n_(.04 if raw(k) else .02, EST + 'over the 9 mm of the rail. One layer of foil is 0.015'), unit='mm')
        s.add(f'height of block {b + 1}', 0, 'rail_block_pair', unit='mm')
        s.add(f'jaw, height of area {b + 1}', 0, n_(.025, 'drawing: flat 0.1 over all and 0.05 per area'), unit='mm')
        s.add(f'side size of block {b + 1}', 0, 'rail_block_pair', unit='mm')
        s.add(f'jaw, place of the four holes {b + 1}', 0, HOLE_C if on(k, 'holes') else HOLE_B, unit='mm')
        s.add(f'jaw, turn of the four holes {b + 1}', 0, HOLE_C if on(k, 'holes') else HOLE_B, unit='mm')
        for c in range(4):
            s.add(f'jaw face at screw {b + 1}{"abcd"[c]}', 0, n_(.025, 'drawing: flat 0.05 per area'), unit='mm')
            s.add(f'shim {b + 1}{"abcd"[c]}', 0, shim, unit='mm')
    s.add('play of the blocks', 0, 'rail_play' if not preload else (0, 1e-6, 'uniform', 'preload: no play'), unit='mm')
    s.add('play of the M3 threads, to each side', 0, (.010, .097, 'uniform', 'ISO 965, 6H 2.675 to 2.775 and 6g 2.580 to 2.655, from memory'), unit='mm')
    sx, sz = np.array([1, 1, -1, -1.]), np.array([1, -1, 1, -1.])
    X = np.concatenate([x + sx * ax for x in (-20, 20)])
    Z = np.concatenate([sz * az] * 2)
    M = np.stack([np.ones(8), X, Z], 1)                   # height, pitch, roll of the jaw
    ML = np.stack([np.ones(4), np.array([-20 - ax, -20 + ax, 20 - ax, 20 + ax])], 1)
    xg = np.linspace(-75, 75, 31)
    modes = [np.cos, np.sin, np.cos]
    H = [1 / (1 + EI * (i * math.pi / 150) ** 4 / kb) for i in (1, 2, 3)]      # the steel rail does not follow short waves

    def rest(e, M, kc, play):
        """e (n, m): what the m springs would be pressed if the jaw did not move. Finds the place of least energy, gives the forces"""
        q = np.zeros((e.shape[0], M.shape[1]))
        for _ in range(12):
            v = e + q @ M.T
            f = v - np.clip(v, -play, play)
            on = (f != 0) + 1e-3
            A = np.einsum('ni,ij,ik->njk', on, M, M)
            q = q - np.linalg.solve(A, (f @ M)[..., None])[..., 0]
        v = e + q @ M.T
        return kc * (v - np.clip(v, -play, play))

    def f(d):
        w = [d[f'form of the seat, {i} half waves'] for i in (1, 2, 3)]
        g = sum(np.multiply.outer(w[i], modes[i]((i + 1) * math.pi * xg / 150)) for i in range(3))
        size = d['flatness of the seat, 150 long'] / np.maximum(g.max(1) - g.min(1), 1e-6)
        e = np.empty((len(size), 8))
        for b, xb in enumerate((-20.0, 20.0)):
            pads = np.stack([d[f'jaw face at screw {b + 1}{"abcd"[c]}'] + d[f'shim {b + 1}{"abcd"[c]}'] for c in range(4)], 1)
            h = pads.mean(1) + d[f'height of block {b + 1}'] + d[f'jaw, height of area {b + 1}']
            pitch, roll = pads @ sx / 4 / 5.0, pads @ sz / 4 / 7.5              # screws 10 x 15 apart
            for c in range(4):
                x = xb + sx[c] * ax
                rail = sum(H[i] * w[i] * modes[i]((i + 1) * math.pi * (x - 0) / 150) for i in range(3)) * size
                e[:, 4 * b + c] = h + pitch * sx[c] * ax + roll * sz[c] * az - rail - d[f'seat lies askew at block {b + 1}'] / 9 * sz[c] * az
        p = np.asarray(d['play of the blocks'])[:, None] / 2
        F = rest(e, M, kc, p)
        t = d['play of the M3 threads, to each side']
        free = lambda v, a: v - np.clip(v, -a, a)
        el = np.empty((len(size), 4))
        for b in (0, 1):
            o = free(d[f'jaw, place of the four holes {b + 1}'] / 2, t) + d[f'side size of block {b + 1}']
            turn = free(d[f'jaw, turn of the four holes {b + 1}'] / 2, t) / 9.0  # screws 9.0 from the middle of the block
            el[:, 2 * b], el[:, 2 * b + 1] = o - turn * ax, o + turn * ax
        G = rest(el, ML, 2 * kc, p)
        if want == 'drag':
            return MU * (np.abs(F).sum(1) + np.abs(G).sum(1) + 4 * preload) + WIPER
        corner = np.abs(F).reshape(-1, 2, 4).max(2) + np.repeat(np.abs(G).reshape(-1, 2, 2).max(2)[..., None], 1, 2)[..., 0] / 2
        return 100 * (corner.max(1) + preload / 4) / (C0 / 4)
    s.chain(f)


def hiwin_reference(kblock=59e3):
    """the same model with only the errors HIWIN allows: seat bow 0.035 over 200 and two blocks 0.03 apart. Drag in N"""
    bed = 3500 / 5 * 9 * 20
    k1 = 1 / (1 / kblock + 1 / bed)
    kt = k1 * STEEL_L ** 2 / 12
    bow = 8 * .035 / 200 ** 2 * 20                        # slope of the rail at each block, rad
    step = .03 / 40                                       # tilt of the jaw line
    F = 2 * (bow + step) * kt / (STEEL_L / math.sqrt(12))
    return MU * F + WIPER, (bow + step) * 1000


# ================================================================ 3. closed: pads and rubber stop
def closed(k, stop=None, name=None, need=0.0, what='gap'):
    """jaw datum = cross groove of the finger. g = gear against the middle of the shell. Smaller of the two gaps rubber to jaw end when the pads touch.
    The errors of both sides move the gear before the plate is tightened, see the top of this file"""
    stop = stop if stop is not None else stop_x(k)
    how = 'level' if on(k, 'level') else 'fixed' if on(k, 'fixed') else 'springs'
    thick = wall_x(k) + stop
    s = stack(name or 'Closed stop, room left when the pads touch', k, (need, None) if what == 'gap' else (-.5, .5))
    s.add('layers of the stop', thick - whole(thick), (-.001, .001, 'uniform', 'whole layers. Our slicer printed 4.3 as 4.4, 2.0 stays 2.0'))
    s.add('shrinkage of the shells', 0, scale(k), length=D.END_IN, share='scale')
    s.add('gear off its place', 0, dict(fixed=u_(PLAY_G, 'rail/DESIGN.md: 0.3 of play round the screws of the motor plate'), level=n_(.15, EST + 'both sides measured with a caliper, the plate pushed until they are equal'),
                                        springs=n_(.10, EST + 'friction of the loose plate, rubber not squeezed alike'))[how])
    for a in ('R', 'L'):
        s.add(f'end wall {a}', 0, row('print_face', k))
        s.add(f'dowels, shell {a} along x', 0, 'print_pos')
        s.add(f'rubber stop {a}', 0, 'tpu_all')
        s.add(f'glue under stop {a}', 0, (-.08, 0, 'uniform', 'glue_film 0.02 to 0.10, drawn 0.10'))
        s.add(f'jaw {a}, groove to the far end', 0, LONG)
        s.add(f'jaw {a}, groove to the threads of the rack', 0, LONG)
        s.add(f'rack {a} on its screws', *rack_play(k))
        s.add(f'rack {a}, holes to teeth', 0, n_(.1, EST + 'JLCMC states nothing'))
        s.add(f'play of the teeth {a}', 0, u_(.042, 'half of `gear_play` against its mean: the jaw stands on one side of its play'))
        s.add(f'finger {a}, key to pad face', 0, row('print_xy', k))
        s.add(f'key {a} in its groove', 0, u_(.075, '5.9 in 6.05'))
        s.add(f'pad {a}, thickness', 0, 'tpu_all')

    def f(d):
        pad = {a: d[f'finger {a}, key to pad face'] + d[f'key {a} in its groove'] + d[f'pad {a}, thickness'] for a in 'RL'}
        e = {a: d[f'jaw {a}, groove to the threads of the rack'] + d[f'rack {a} on its screws'] + d[f'rack {a}, holes to teeth'] - d[f'play of the teeth {a}'] for a in 'RL'}
        room = {a: D.JAW_X[0] - stop - d[f'end wall {a}'] + d['shrinkage of the shells'] + d[f'dowels, shell {a} along x'] * .5 - d[f'rubber stop {a}'] + d['layers of the stop'] - d[f'glue under stop {a}'] - d[f'jaw {a}, groove to the far end']
                for a in 'RL'}                                                                                              # way of each jaw from its drawn closed place to the rubber
        g = d['gear off its place']
        if how == 'level':
            g = np.clip(g - (e['R'] - e['L']) / 2, -PLAY_G, PLAY_G)
        elif how == 'springs':                                                                                              # no fingers on, both jaws on their stops: R stands at -room R, L at -room L
            g = np.clip(g - (room['R'] - room['L'] + e['R'] - e['L']) / 2, -PLAY_G, PLAY_G)
        x = {'R': g + (pad['R'] + pad['L'] + e['R'] - e['L']) / 2, 'L': -g + (pad['R'] + pad['L'] + e['L'] - e['R']) / 2}      # how far each jaw stands out of its drawn place when the pads touch
        if what == 'middle':
            return g + (pad['L'] - pad['R'] + e['R'] - e['L']) / 2
        gap = {a: room[a] + x[a] for a in 'RL'}
        return np.minimum(gap['R'], gap['L'])
    s.chain(f)
    return s


def block_closed(k, length, name):
    """hand without fingers: the jaws stand on the rubber stops, squeezed a little. Is there air between block and the thick corner of the wall?"""
    stop = stop_x(k)
    s = stack(name, k, (0, None))
    nominal = -(D.BLK_X[0] - length / 2 - (D.JAW_X[0] - stop)) * -1 - (CORNER_C if on(k, 'corner') else CORNER_B)
    s.add('block to the thick corner at the stop', nominal, (-.001, .001, 'uniform', 'params.py, params_body.py CORNER_X'))
    s.add('layers of the stop', whole(wall_x(k) + stop) - (wall_x(k) + stop), (-.001, .001, 'uniform', 'whole layers, 4.3 came out as 4.4'))
    s.add('rubber squeezed', *squeezed(k))
    s.add('rubber stop', 0, 'tpu_all')
    s.add('corner against the end wall', 0, 'print_pos')
    s.add('jaw, far end to the holes of the block', 0, 'cnc_m_30', gain=-1)
    s.add('jaw on the block', 0, 'cnc_pos')
    s.add('length of the block', 0, n_(.2, EST + 'plastic caps'), gain=.5)


def rack_far(k):
    """hand without fingers on its closed stop: far end of the rack to the end wall. Pushing the racks toward this end takes some of the room"""
    stop = stop_x(k)
    s = stack('Far end of the rack to the closed end wall, no fingers', k, (0, None))
    s.add('rack to the wall at the stop', D.END_IN - (D.RACK_L / 2 - D.RACK_X + D.JAW_X[0] - stop) - (whole(wall_x(k) + stop) - (wall_x(k) + stop)) * -1, (-.001, .001, 'uniform', 'params.py'))
    s.add('rubber squeezed', *squeezed(k))
    s.add('rubber stop', 0, 'tpu_all')
    s.add('wall beside the rubber', 0, 'print_pos')
    s.add('jaw, far end to the threads of the rack', 0, 'cnc_m_30')
    s.add('rack on its screws', *rack_play(k), gain=-1)
    s.add('rack, holes to its end', 0, n_(.25, EST + 'JLCMC states nothing'))


def open_stop(k):
    """opening at which the first rack meets its rubber"""
    s = stack('Opening at the open stop', k, (140.0, None))
    q = D.STOP_OPEN
    thick = q['x1'] - D.STOP_OPEN_X
    real = layer_steps(round(thick, 3), .2).printed
    s.add('drawn room at 140, rubber in whole layers', q['x1'] - real - (D.STOP_OPEN_X - .3), (-.001, .001, 'uniform', 'params.py'))
    s.add('shrinkage of the shells', 0, scale(k), length=q['x1'], share='scale')
    s.add('gear off its place', 0, n_(.15, EST + 'measured on both sides') if on(k, 'level') else n_(.24, 'friction 0.10 and the two closed stops: rubber 0.3, wall 0.08, jaw length 0.3 on each side, half of the difference, as squares, cut at the play of 0.3'))
    for a in 'RL':
        s.add(f'end wall {a}', 0, row('print_face', k))
        s.add(f'rubber {a}', 0, n_(.15, 'print_height_tuned, 1.4 to 1.6 thick'))
        s.add(f'rack {a} length and place', 0, n_(.25, EST + 'length 78 +/-0.3 on both ends, holes to teeth'))
        s.add(f'jaw {a}, groove to the threads of the rack', 0, LONG)
        s.add(f'rack {a} on its screws', *rack_play(k))
        s.add(f'pad {a}, thickness', 0, 'tpu_all')
        s.add(f'finger {a}, key to pad face', 0, row('print_xy', k))

    def f(d):
        pad = {a: d[f'pad {a}, thickness'] + d[f'finger {a}, key to pad face'] for a in 'RL'}
        e = {a: d[f'jaw {a}, groove to the threads of the rack'] + d[f'rack {a} on its screws'] for a in 'RL'}
        g = np.clip(d['gear off its place'] - (e['R'] - e['L']) / 2, -PLAY_G, PLAY_G)
        x0 = (pad['R'] + pad['L']) / 2                                 # teeth and gear stand so when the pads touch, both sides
        r = []
        for a, sg in (('R', 1), ('L', -1)):
            r.append(d['drawn room at 140, rubber in whole layers'] + d['shrinkage of the shells'] - d[f'end wall {a}'] - d[f'rubber {a}'] - d[f'rack {a} length and place']
                     - sg * g - x0 + (e['R'] + e['L']) / 2)
        return 140 + 2 * np.minimum(*r)
    s.chain(f)


# ================================================================ 4. the two fingertips against each other
def tips(k):
    z0 = D.SEAT_Z - D.RAIL_Z                                              # rail to seat, 11.1
    arm = z0 + TIP
    hole = HOLE_C if on(k, 'holes') else HOLE_B
    s = stack('Pads parallel, air at the tips', k, (-.5, .5))
    s.add('printer not square, both fingers the same way', 0, process('print_skew'), length=TIP * 2, share='skew')
    s.add('pin holes, shells turned against each other', 0, 'print_pos', gain=math.sqrt(2) * TIP / 115)
    for a in 'RL':
        s.add(f'rail askew in its groove {a}', 0, u_(.25, 'groove 9.25, rail 9.0') if raw(k) else n_(.08, 'pushed against the upper wall: print_face_tuned at both ends'), gain=TIP / 140 * (1 if raw(k) else 1.414))
        s.add(f'side size of the two blocks {a}', 0, u_(.03, 'HIWIN class C: 0.03 between two blocks'), gain=TIP / 40)
        s.add(f'jaw {a}, hole rows of the two blocks', 0, hole, gain=.5 * 1.414 * TIP / 40)
        s.add(f'jaw {a}, seat against the lower face', 0, 'cnc_best', gain=TIP / FOOT)
        s.add(f'finger foot {a} not flat', 0, n_(.11, 'print_flat_60 (0.20) x 34/60, both signs'), gain=TIP / FOOT * .5)
        s.add(f'pad face {a} not flat', 0, n_(.1, 'print_flat_60, half of it, both signs'))
        s.add(f'pad {a} thicker at one end', 0, n_(.05, EST + 'bed level over 60'))
    s = stack('Pads parallel across their width of 27', k, (-.3, .3))
    for a in 'RL':
        s.add(f'heights of the two blocks {a}', 0, u_(.03, 'HIWIN class C'), gain=27 / 40)
        s.add(f'jaw back {a}, two areas', 0, n_(.05, 'drawing: 0.1 over all'), gain=27 / 40)
        s.add(f'rail seat {a}, height at both ends', 0, n_(.1 if raw(k) else .05, EST + 'the shell lies crooked on its parting face'), gain=27 / 140)
        s.add(f'key {a} loose in the groove', 0, u_(.15, 'key 5.9 in 6.05, 27 long'))

    s = stack('Height difference of the fingertips', k, (-.3, .3))
    s.add('pin holes, shells up or down', 0, 'print_pos', gain=.707)
    for i, a in enumerate('RL'):
        g = 1 - 2 * i
        s.add(f'groove wall {a}', 0, row('print_face', k), gain=g)
        if raw(k):
            s.add(f'rail in its groove {a}', 0, u_(.125, 'groove 9.25, rail 9.0, not pushed'), gain=g)
        s.add(f'side size of the blocks {a}', 0, 'rail_side', gain=g)
        s.add(f'jaw {a}, hole rows to the seat', 0, ROWS if on(k, 'holes') else 'cnc_m_30', gain=g)
        s.add(f'finger {a}, length', 0, row('print_xy', k), gain=g)
        s.add(f'shell {a}, shrinkage from the dowels to the rail', 0, n_(.06, 'print_scale_tuned on 36 mm, only the difference of the two prints counts'), gain=g)
        s.add(f'jaw {a} leans', 0, n_(.17 / TIP, 'rail, blocks and hole rows in the stack of the parallel pads'), gain=36 * g)       # pad plane 36 from the middle of the two blocks
        s.add(f'finger {a} leans on its foot', 0, n_(.10 / TIP, 'foot not flat, the same stack'), gain=17 * g)                                                             # half of the foot

    s = stack('Sideways offset of the fingertips', k, (-.5, .5))
    for i, a in enumerate('RL'):
        s.add(f'shell {a}, parting line to the bed', 0, 'print_height_tall')
        s.add(f'shell {a}, seat above the bed', 0, 'print_height_tuned', gain=-1)
        s.add(f'rail and block {a}', 0, 'rail_height', gain=-1)
        s.add(f'jaw plate {a}', 0, n_(.05, 'drawing: 5.2 +/-0.05'), gain=-1)
        s.add(f'rail seat {a} askew over 9 mm', 0, n_(.04 if raw(k) else .02, EST + 'one layer of foil is 0.015'), gain=arm / 9)
        s.add(f'jaw {a}, back not square to the seat', 0, n_(.05, 'drawing: flat 0.05, 22 high'), gain=arm / 22)
        s.add(f'finger {a} on its M5', 0, u_(.25, 'hole 5.5 on M5') if raw(k) else n_(.1, EST + 'edge of the finger set flush with the edge of the seat, both 27 wide'))
        s.add(f'finger {a} leans', 0, n_(.1, 'print_square, both signs'), gain=TIP / 27)
    # y of the right jaw is plus and that of the left one minus: both are thrown to the outside by the same error, so the offset is the sum
    if on(k, 'ruler'):
        s.add('a ruler on the front sides of both fingers', 0, n_(.1, EST + 'the second finger is lined up on the first one and then tightened'))
        items = [(c.name, c.gain) for c in s.items]
        for c in s.items:
            c.gain = 1.0

        def f(d):
            tip = sum(g * d[n] for n, g in items if 'ruler' not in n and 'M5' not in n)
            foot = sum((g if g in (1, -1) else g * z0 / arm if 'leans' not in n else 0) * d[n] for n, g in items if 'ruler' not in n and 'M5' not in n)
            return tip - np.clip(foot, -.5, .5) + d['a ruler on the front sides of both fingers']          # the two M5 holes allow 0.25 each
        s.chain(f)


# ================================================================ 5. gaps between jaw and shell
def gaps(k):
    up = 0 if raw(k) else .125                                            # rail pushed to the wall toward the fingertips

    def z_chain(name, nominal, side, extra):
        """side +1: the gap lies above the jaw"""
        s = stack(name, k, (.1, None))
        s.add('gap in the CAD', nominal - side * up, (-.001, .001, 'uniform', 'params.py' + ('' if raw(k) else ', rail 0.125 higher in its groove')))
        s.add('groove wall', 0, row('print_face', k), gain=side)
        if raw(k):
            s.add('rail in its groove', 0, u_(.125, 'groove 9.25, rail 9.0'), gain=-side)
        s.add('side size of the block', 0, 'rail_side', gain=-side)
        for a in extra:
            s.add(*a[:3], **(a[3] if len(a) > 3 else {}))
        return s
    tilt = ('jaw tilted, 72 from the middle of the blocks', 0, n_(.003, EST + 'groove and hole rows, see the parallel pads'), dict(gain=72))     # the neck ends at x 36, the middle of the blocks is -36
    s = z_chain('Shell lip above the jaw', B.LIP_Z - D.SEAT_Z, 1, [('lip face', 0, row('print_face', k), dict(gain=-1)), ('jaw, hole rows to the top', 0, 'cnc_m_30', dict(gain=-1)), tilt])
    s = z_chain('Nose above the edge of the window', D.NOSE['z'][0] - D.WINDOW['z'][0], -1, [('edge of the window', 0, row('print_face', k), dict(gain=-1)), ('jaw, hole rows to the nose screws', 0, 'cnc_m_30'),
                ('nose, its own size', 0, row('print_xy', k), dict(gain=-.5)), ('inserts of the nose', 0, 'insert_pos', dict(gain=.7)), tilt])
    s = z_chain('Block below the root of the lip', B.LIP_ROOT[1] - D.RAIL_Z - 10, 1, [('root of the lip', 0, row('print_face', k), dict(gain=-1)), ('width of the block', 0, n_(.1, EST + 'HIWIN gives no limit'), dict(gain=-.5))])
    s = z_chain('Block above the solid cheek', D.RAIL_Z - 10 - B.CHEEK_Z, -1, [('cheek', 0, row('print_face', k), dict(gain=-1)), ('width of the block', 0, n_(.1, EST + 'HIWIN gives no limit'), dict(gain=-.5))])

    def y_chain(name, nominal, side, extra):
        """side +1: the gap lies on the outside of the jaw (toward the shell wall). Seat and wall are both heights above the bed"""
        s = stack(name, k, (.1, None))
        s.add('gap in the CAD', nominal, (-.001, .001, 'uniform', 'params.py'))
        for a in extra:
            s.add(*a[:3], **(a[3] if len(a) > 3 else {}))
        return s
    # seat height and wall height are full layers, see layer_steps
    seat_h, room_h = layer_steps(B.YO - D.RAIL_Y).printed, layer_steps(B.YO - B.ROOM_Y).printed
    y_chain('Back of the block to the wall', D.RAIL_Y - 2.0 - B.ROOM_Y + 2 * (B.ROOM_Y - (D.RAIL_Y - 2.0)), 1,
            [('seat and wall, two heights in one print', 0, 'print_height_own'), ('seat sanded or foiled', 0, (-.10, .05, 'uniform', EST + 'a few strokes') if not raw(k) else (-.001, .001, 'uniform', 'not sanded')),
             ('free height H1 of the block', 0, n_(.05, EST + 'HIWIN 2.0, no limit'))])
    win_h = layer_steps(B.YO - B.WIN_Y).printed
    y_chain('Neck to the side of the window', (B.YO - D.NECK_Y1) - win_h, 1,
            [('seat and window, two heights in one print', 0, 'print_height_own'), ('rail and block', 0, 'rail_height'), ('jaw, step to the neck', 0, n_(.05, 'drawing: 2.95 +/-0.05'), dict(gain=-1)), ('shims', 0, 'shim_0_1')])
    y_chain('Neck in front of the rail', D.RAIL_FRONT - D.NECK_Y1, 1, [('rail and block', 0, 'rail_height'), ('jaw, step to the neck', 0, n_(.05, 'drawing: 2.95 +/-0.05'), dict(gain=-1)), ('height of the rail', 0, n_(.05, EST + 'HIWIN 6.5, no limit'), dict(gain=-1))])

    s = stack('Finger beside the lip', k, (.1, None))
    s.add('gap in the CAD', B.LIP_Y - 13.5, (-.001, .001, 'uniform', 'params_body.py LIP_Y, finger 27 wide'))
    s.add('lip edge, height above the bed', 0, 'print_height_tall', gain=-1)
    s.add('seat above the bed', 0, 'print_height_tuned')
    s.add('rail and block', 0, 'rail_height')
    s.add('finger on its M5', 0, u_(.25, 'hole 5.5 on M5') if raw(k) else n_(.1, EST + 'set flush with the seat'))
    s.add('finger, width', 0, 'print_height_tall', gain=-.5)

    s = z_chain('Tip of the finger screw above the deck', .5, -1, [('screw M5 x 16', 0, 'screw_length_12_16', dict(gain=-1)), ('foot of the finger, 8.5', 0, row('print_xy', k)), ('washer', 0, 'washer_m5'), ('jaw, hole rows to the seat', 0, ROWS if on(k, 'holes') else 'cnc_m_30'),
                ('notch of the deck', 0, row('print_face', k)), ('deck not flat', 0, n_(.3, 'drawing: flat within 0.3') if raw(k) else (-.2, 0, 'uniform', 'change: middle 0 to 0.2 low') if on(k, 'deck') else (-.3, 0, 'uniform', 'BUILD.md step 8: middle bent low, never high'), dict(gain=-1)), ('deck, thickness', 0, 'sheet_1_5', dict(gain=-1)), ('deck up or down in its slot', 0, u_(.1, 'params_body.py DECK c, it falls to the side that points down'), dict(gain=-1))])
    sag = n_(.3, 'drawing: flat within 0.3') if raw(k) else (-.2, 0, 'uniform', 'change: middle 0 to 0.2 low, never more') if on(k, 'deck') else (-.3, 0, 'uniform', 'BUILD.md step 8: middle bent low, never high')
    rows = ROWS if on(k, 'holes') else 'cnc_m_30'
    # the deck lies above the nose and below the finger seat: a middle that hangs low helps the screw and hurts the nose
    s = z_chain('Top of the nose below the deck', D.DECK_Z[0] - D.NOSE['z'][1], 1, [('jaw, hole rows to the nose screws', 0, 'cnc_m_30', dict(gain=-1)), ('inserts of the nose', 0, 'insert_pos', dict(gain=.7)),
                ('nose, its own size', 0, row('print_xy', k), dict(gain=-.5)), ('jaw tilted, 58 from the middle of the blocks', 0, n_(.003, EST + 'as above'), dict(gain=-58)), ('slot of the deck', 0, row('print_face', k)),
                ('deck up or down in its slot', 0, u_(.1, 'params_body.py DECK c')), ('deck not flat', 0, sag)])
    s.need = (0.0, math.inf)                                              # a light rub does no harm, as for the spring in rail_drive.py
    s = stack('Round corner of the jaw beside the edge of the deck', k, (.1, None))
    s.add('gap in the CAD', .47 + .48 * up, (-.001, .001, 'uniform', 'corner r 1.5 at y 13.4, z 99.0; edge of the deck y 14.3, z 99.5'))
    for a, v, g in (('jaw, hole rows to the seat', rows, .48), ('jaw tilted, 50 from the middle of the blocks', n_(.15, EST + 'as above'), .48), ('deck, thickness', 'sheet_1_5', -.48), ('deck not flat', sag, -.48), ('deck up or down in its slot', u_(.1, 'params_body.py DECK c'), -.48),
                    ('deck to one side in its slot', u_(.25, 'deck 28.6, slot 29.1'), -.87), ('deck, half width', n_(.1, 'cnc_m_30, half'), -.87), ('shell, seat to the parting line', 'print_height_tall', .87), ('jaw, plate to the corner', 'cnc_m_6', .87)):
        s.add(a, 0, v, gain=g)
    # the finger seat of one jaw passes the screw heads in the thin plate of the other jaw
    s = stack('Finger seat beside the screw heads of the other jaw', k, (.1, None))
    s.add('gap in the CAD', D.JAW_Y[0] - D.BLK_PROUD - D.SEAT_Y, (-.001, .001, 'uniform', 'params.py JAW_Y, BLK_PROUD, SEAT_Y'))
    for a in 'RL':
        s.add(f'shell {a}, parting line to the bed', 0, 'print_height_tall').add(f'shell {a}, seat above the bed', 0, 'print_height_tuned', gain=-1).add(f'rail and block {a}', 0, 'rail_height', gain=-1)
    s.add('jaw, back of the plate to the edge of the seat', 0, LONG).add('jaw plate', 0, n_(.05, 'drawing: 5.2 +/-0.05'), gain=-1)
    s.add('countersink too small or too large', 0, 'csk_width', gain=.5).add('rail seat bent', 0, n_(.5 if raw(k) else .1, 'print_flat_150, both signs'))
    # hand without fingers on both squeezed rubber stops: the two metal seats must not hit each other
    stop = stop_x(k)
    s = stack('Metal finger seats apart on the closed stops, no fingers', k, (0, None))
    s.add('gap in the CAD', 2 * (D.SEAT_X0 - (D.JAW_X[0] - stop) + (whole(wall_x(k) + stop) - (wall_x(k) + stop)) + squeezed(k)[0]), (-.001, .001, 'uniform', 'params.py SEAT_X0, rubber squeezed'))
    s.add('shrinkage of the shells', 0, scale(k), length=D.END_IN, share='scale', gain=-2)
    for a in 'RL':
        s.add(f'end wall {a}', 0, row('print_face', k)).add(f'rubber stop {a}', 0, 'tpu_all').add(f'glue under stop {a}', 0, (-.08, 0, 'uniform', 'glue_film 0.02 to 0.10, drawn 0.10')).add(f'jaw {a}, far end to the edge of the seat', 0, LONG)
    s = stack('Block of 29.9 to the corner at the open stop', k, (0, None))
    s.add('gap in the CAD', B.CORNER_X[1] - (D.BLK_X[1] + D.STROKE / 2 + BLOCK_LC / 2) - .26 - .35, (-.001, .001, 'uniform', 'params_body.py CORNER_X, jaw 0.26 past 140, rubber squeezed by 0.35'))
    s.add('rubber', 0, n_(.15, 'print_height_tuned')).add('rack length and place', 0, n_(.25, EST + 'as at the open stop')).add('rack on its screws', *rack_play(k), gain=-1).add('jaw, holes of the block to the threads of the rack', 0, 'cnc_m_30')
    s.add('corner against the end wall', 0, 'print_pos').add('length of the block', 0, n_(.2, EST + 'plastic caps'), gain=-.5)

    # corner cut of the jaw against the filled corner of the closed end wall, on the stop with squeezed rubber
    stop = stop_x(k)
    over = D.JAW_X[0] - stop - squeezed(k)[0]
    s = stack('Far end of the jaw to the shoulder', k, (.1, None))
    s.add('gap in the CAD at this travel', .8 + (.9 - over) / math.sqrt(2) - up / math.sqrt(2), (-.001, .001, 'uniform', 'params_body.py HAUNCH: 0.8 at 0.9 of travel past closed'))
    r = 1 / math.sqrt(2)
    s.add('filled corner', 0, row('print_face', k), gain=-1)
    s.add('groove wall', 0, row('print_face', k), gain=r)
    s.add('rubber stop', 0, 'tpu_all', gain=r)
    s.add('jaw, corner cut', 0, 'cnc_m_6', gain=-1)
    s.add('jaw, hole rows to the top', 0, 'cnc_m_30', gain=-r)
    s.add('side size of the block', 0, 'rail_side', gain=-r)


def rack_threads(k):
    s = stack('Three rack screws start', k, (0, None), n=100000)
    for i in range(3):
        s.add(f'thread {i + 1} in the jaw', 0, n_(.21, 'drawing: only ISO 2768-m, +/-0.3 between two, 0.21 for one') if k != 'C' else HOLE_C)
        s.add(f'hole {i + 1} in the rack', 0, n_(.1, EST + 'JLCMC states nothing'))

    def f(d):
        e = np.stack([d[f'thread {i + 1} in the jaw'] + d[f'hole {i + 1} in the rack'] for i in range(3)])
        return (RAIL_HOLE - M3) / 2 - (e.max(0) - e.min(0)) / 2
    s.chain(f)


def block_threads(k):
    """a countersunk head sits in its cone, so the screw can only use the play of its thread"""
    s = stack('Four countersunk heads of one block seat', k, (0, None), n=100000)
    for i in range(4):
        for ax in 'xz':
            s.add(f'cone {i + 1} {ax}', 0, HOLE_C if on(k, 'holes') else HOLE_B)
            s.add(f'thread {i + 1} of the block {ax}', 0, n_(.05, EST + 'HIWIN gives no limit'))
    s.add('play of the M3 threads', 0, (.010, .097, 'uniform', 'ISO 965, 6H and 6g, from memory'))

    def f(d):
        q = {ax: np.stack([d[f'cone {i + 1} {ax}'] - d[f'thread {i + 1} of the block {ax}'] for i in range(4)]) for ax in 'xz'}
        q = {ax: v - v.mean(0) for ax, v in q.items()}
        px, pz = np.array([5, 5, -5, -5.]), np.array([7.5, -7.5, 7.5, -7.5])
        w = (px[:, None] * q['z'] - pz[:, None] * q['x']).sum(0) / 325
        r = np.hypot(q['x'] + w * pz[:, None], q['z'] - w * px[:, None]).max(0)
        return d['play of the M3 threads'] + .10 - r                      # 0.10: a head that stands 0.1 higher on its cone still leaves 0.5 beside the springs
    s.chain(f)


def extra():
    """single numbers for the page"""
    from stack import expansion
    lo, hi = -1.0, .5
    root = (D.NECK_X0 - D.JAW_R['root'], D.JAW_Y[1] + D.JAW_R['root'], D.JAW_R['root'])          # round where the neck starts: center x, y, radius
    x = root[0] + math.sqrt(root[2] ** 2 - (root[1] - D.BLOCK_Y) ** 2)
    ref = hiwin_reference()
    from statistics import NormalDist
    nd = NormalDist((4.0 + 5.5) / 2, .25)                                 # limits = 3 sigma
    return dict(rejected_normal=100 * (1 - nd.cdf(5.2) + nd.cdf(4.8)), self_close=SPR_CLOSED - 0.1 * 500 / D.RP, grown=expansion(140, ('PET-CF flat', 'steel'), 35), rejected=100 * (1 - .4 / (hi - lo)), between=40 - BLOCK_LC, neck=x - (D.BLK_X[1] + BLOCK_LC / 2),
                hiwin_drag=ref[0], hiwin_tilt=ref[1], hiwin_drag_pre=hiwin_reference(110e3)[0] + MU * 8 * .02 * 1860 / 4)


def main():
    for k in ('A', 'B', 'C'):
        rail_fit(k)
        seat(k)
        for w in ('drag', 'load'):
            guide(k, '', w)
            guide(k, '', w, kblock=110e3, preload=.02 * 1860)
        if k == 'A':
            closed('B', STOP_X['old'], 'Closed stop, CAD before the small revision')
        closed(k)
        closed(k, name=FULL, need=round(DROP * GRIP, 2))
        closed(k, name=MIDDLE, what='middle')
        block_closed(k, BLOCK_L, 'Block to the closed corner, no fingers')
        block_closed(k, BLOCK_LC, CLONE)
        rack_far(k)
        open_stop(k)
        tips(k)
        gaps(k)
        rack_threads(k)
        block_threads(k)
    os.makedirs(OUT, exist_ok=True)
    rows, sizes = [], []
    for name, by in PICK.items():
        for k, s in by.items():
            top = '; '.join(f'{a} {p:.0f} %' for a, p, _ in s.result.sensitivity[:3])
            rows.append({'stack': name, 'state': k} | {a: v for a, v in s.summary().items() if a not in ('stack', 'biggest', 'biggest_percent')} | {'biggest': top})
            sizes += s.csv_rows()
    write_csv(os.path.join(OUT, 'rail_guides.csv'), rows)
    write_csv(os.path.join(OUT, 'rail_guides_sizes.csv'), sizes)
    from stack import write_csv as _w                                    # one change alone, for the few stacks that need one
    alone = []
    for what, fn in (('groove', rail_fit), ('holes', lambda k: (tips(k), guide(k, '', 'drag'), guide(k, '', 'drag', kblock=110e3, preload=37.2), block_threads(k))), ('shims', lambda k: (guide(k, '', 'drag'), guide(k, '', 'drag', kblock=110e3, preload=37.2))),
                     ('stop', lambda k: (closed(k), closed(k, name=FULL, need=.34), block_closed(k, BLOCK_LC, CLONE))), ('fixed', lambda k: (closed(k), closed(k, name=FULL, need=.34), closed(k, name=MIDDLE, what='middle'))),
                     ('fixed+stop', lambda k: (closed(k), closed(k, name=FULL, need=.34))), ('deck', gaps), ('level', lambda k: (closed(k), closed(k, name=FULL, need=.34), closed(k, name=MIDDLE, what='middle'), open_stop(k))),
                     ('racks', lambda k: (closed(k), closed(k, name=FULL, need=.34), closed(k, name=MIDDLE, what='middle'), open_stop(k))), ('corner', lambda k: block_closed(k, BLOCK_LC, CLONE))):
        fn('B+' + what)
        for name, by in PICK.items():
            if 'B+' + what in by:
                b, c = by['B'].result, by['B+' + what].result
                if what == 'deck' and abs(b.outside - c.outside) < .1:
                    continue
                alone.append(dict(change=what, stack=name, outside_before=round(b.outside, 3), outside_after=round(c.outside, 3), usual_before=f'{b.usual[0]:.2f} to {b.usual[1]:.2f}', usual_after=f'{c.usual[0]:.2f} to {c.usual[1]:.2f}'))
    _w(os.path.join(OUT, 'rail_guides_changes.csv'), alone)
    return rows, alone


def page(rows, alone):
    """rail_guides.md. Every number comes from the stacks above"""
    R = {(r['stack'], r['state']): r for r in rows}
    A1 = {(r['change'], r['stack']): r for r in alone}
    S = lambda n, k: PICK[n][k].result
    x = extra()
    pc = lambda v: 'under 0.01' if v < .01 else f'{v:.2f}' if v < 1 else f'{v:.0f}'
    sp = lambda n, k: f"{S(n, k).usual[0]:.2f} to {S(n, k).usual[1]:.2f} {PICK[n][k].unit}"
    word = {'fits, also at the worst case': 'Fits', 'fits in practice': 'Fits', 'tight': 'Tight, check it', 'does not fit': 'Change or check'}
    DR, DP, LO = 'Drag of one jaw from errors and wipers', 'Drag of one jaw from errors and wipers, rail with preload', 'Most loaded corner of a block, rail with preload'
    HEADS = 'Four countersunk heads of one block seat'
    NOSE_D = 'Top of the nose below the deck'
    ROOM, OPEN, FLAT, END = 'Closed stop, room left when the pads touch', 'Opening at the open stop', 'Rail seat flat enough for HIWIN, no preload', 'Rail end to the end wall'
    out = [f"""# Tolerances of OLGA Rail: rails, jaws and fingertips

> **Status: calculated.** Nothing is built and nothing is measured. The limits come from [process.json](process.json), the method is on the page [How the calculation works](README.md#how-the-calculation-works).

No part is exactly as drawn. This page adds up the small errors of rails, blocks, jaws and fingers and shows what is left of every gap. "Usual" holds 99.7 of 100 hands. "Outside" is the share of hands that miss the need.

**The short answer**

- **The two rails cannot fight each other.** Each jaw rides on its own rail, only the gear joins them. So the limits of HIWIN for two rails under one plate do not count here. What can jam a jaw are its own two blocks, {40} mm apart on one rail.
- **The jaws run, but a rail with preload can feel heavy.** Errors and wipers usually cost {sp(DR, 'B')} per jaw. Up to 7.9 N the hand still passes its trial with 0.3 N m. With preload {S(DP, 'B').outside:.0f} of 100 jaws are above that, after the changes {S(DP, 'C').outside:.0f}. The jaw is taken as stiff here, so the real drag is lower.
- **The pads meet before the rubber stops, if you keep to step 9 of the build page.** There the springs hold both jaws on their rubber while the motor plate is loose, so the gear rolls to the right place by itself. Then the rubber comes first in only {pc(S(ROOM, 'B').outside)} of 100 hands. When the plate is tightened anywhere else in its play, it is {pc(A1['fixed', ROOM]['outside_after'])} of 100. For the full grip on paper or thin sheet the stop must stay {DROP * GRIP:.2f} mm away: {S(FULL, 'B').outside:.0f} of 100 hands miss that, with a thinner stop {pc(S(FULL, 'C').outside)}.
- **A good rail may not fit between the end walls.** HIWIN lets the first hole sit 4.0 to 5.5 mm from the end. Our page accepts 4.8 to 5.2, so {x['rejected_normal']:.0f} to {x['rejected']:.0f} of 100 good rails would need turning or grinding (it depends on how the real values are spread, nobody publishes that). A rail groove that is 0.8 mm longer at the end with the window solves it, with the longer end of the rail put there.

## All results

Need and results are in mm, drag in N, load in percent of the static load of the maker.

| What | Need | Drawn | As printed: usual (outside %) | Our pages today: usual (outside %) | With the changes: usual (outside %) | Worst case today | Biggest causes today | Result |
|---|---|---|---|---|---|---|---|---|"""]
    for n, by in PICK.items():
        if 'B' not in by:
            continue
        c = {k: f"{S(n, k).usual[0]:.2f} to {S(n, k).usual[1]:.2f} ({pc(S(n, k).outside)})" if k in by else '-' for k in 'ABC'}
        b, z = S(n, 'B'), S(n, 'C') if 'C' in by else S(n, 'B')
        top = ', '.join(f'{a} {p:.0f} %' for a, p, _ in b.sensitivity[:2]).replace('scale', 'shrinkage').replace('skew', 'printer not square')
        out.append(f"| {n} | {by['B'].need_text()} | {b.nominal:.2f} | {c['A']} | {c['B']} | {c['C']} | {b.worst[0]:.2f} to {b.worst[1]:.2f} | {top} | {word[z.verdict]} |")
    a1 = lambda w, n: f"{pc(A1[w, n]['outside_before'])} to {pc(A1[w, n]['outside_after'])} of 100 outside"
    out.append(f"""
All stacks: [rail_guides.csv](results/rail_guides.csv). Every size with its limits and source: [rail_guides_sizes.csv](results/rail_guides_sizes.csv). Script: [rail_guides.py](rail_guides.py).

![Room for the full grip, today](results/rail_guides_stop_today.png)

![Room for the full grip, with the changes](results/rail_guides_stop_changed.png)

![Drag of one jaw on a rail with preload, today](results/rail_guides_drag_today.png)

## What matters most

**Running free.** HIWIN wants the seat of an MGN9 rail flat within 0.035 mm on 200 mm, that is {PICK[FLAT]['B'].need[1]:.3f} on our 150. A printed seat after ruler, sandpaper and foil is flat within 0.10, so {S(FLAT, 'B').outside:.0f} of 100 seats miss the figure of HIWIN. We calculated what that does here: with the errors that HIWIN itself allows, a jaw drags {x['hiwin_drag']:.1f} N. Our jaw drags {S(DR, 'B').mean:.1f} N on average. A seat as printed, without sanding, is a different story: {S(DR, 'A').outside:.0f} of 100 jaws are above 7.9 N. So the ruler check is a must.

After the ruler check the seat is no longer the main cause. The countersunk holes in the jaw and the thin shims are: one thicker shim tilts its block. The most loaded ball row corner carries up to {S(LO, 'B').usual[1]:.0f} % of its static load, {S(LO, 'C').usual[1]:.0f} % after the changes.

**Rail heavier or lighter.** One of the shops calls its preload "heavier than standard". Take the light rail if you can choose.

**Heavy and without power.** The springs pull a closed jaw with 21.8 N and the motor brakes with about 4 N of that. At a drag of {S(DP, 'B').usual[1]:.1f} N only {x['self_close'] - S(DP, 'B').usual[1]:.0f} N are left to close the hand by itself. One more reason to check the drag before the gear goes in.

**Closed.** The room between jaw and rubber depends on {len(PICK[ROOM]['B'].items)} sizes, none of them stands out. So a tighter drawing does not help. A little more room does. Do not push the motor plate to make both jaws stand equally far out: that sets the middle a little better ({S(MIDDLE, 'B').usual[1]:.2f} becomes {A1['level', MIDDLE]['usual_after'].split(' to ')[1]} mm), but one jaw then leaves its rubber and {S(FULL, 'B').outside:.0f} of 100 hands without the full grip become {pc(A1['level', FULL]['outside_after'])}.

**Under the deck.** The deck lies between the noses and the finger screws. Hanging low is good for the screws and bad for the noses. With the middle up to 0.3 low, {pc(S(NOSE_D, 'B').outside)} of 100 noses rub on it, with 0.2 at most {pc(S(NOSE_D, 'C').outside)}. The screw keeps {S('Tip of the finger screw above the deck', 'C').usual[0]:.2f} mm or more. The thick spring below the deck gains the same, see [rail_drive.md](rail_drive.md).

**Fingertips.** The pads usually stand parallel within {S('Pads parallel, air at the tips', 'B').usual[1]:.2f} mm at the tips, the soft pads take that. The largest cause is a printer that is not square: both fingers get the same lean, and it counts twice. The tips usually differ by up to {S('Height difference of the fingertips', 'B').usual[1]:.2f} mm in height and {S('Sideways offset of the fingertips', 'B').usual[1]:.2f} mm sideways. The note on the Jaw drawing brings the height to {S('Height difference of the fingertips', 'C').usual[1]:.2f}. Line both fingers up with a ruler, and sand the longer one if you still see a step.

**Gaps between jaw and shell.** All of them stay open, also between the finger seat and the screw heads of the other jaw ({sp('Finger seat beside the screw heads of the other jaw', 'B')}). The tightest ones are the back of the block to the wall ({sp('Back of the block to the wall', 'B')}) and the finger screw above the deck ({sp('Tip of the finger screw above the deck', 'B')}).

**A block of 29.9 instead of 28.9 mm.** HIWIN allows 29.9 as the longest size. Between the two blocks {x['between']:.1f} mm stay free, and {x['neck']:.1f} mm to the round neck of the jaw. Only the closed end is close: without fingers the plastic cap of the block can touch the shell before the rubber stops the jaw, in {pc(S(CLONE, 'B').outside)} of 100 hands. The cap holds the balls and must never be a stop.

**Heat.** At 60 °C the shell grows {x['grown']:.2f} mm more than the steel rail on the 140 mm between the outer screws. The screws have air for that. The jaw does not care, its blocks slide along the rail.

**Creep.** Plastic settles under the rail screws. Tighten them again after one day, as step 3 of the build page says.

## Changes that we propose

| Change | Alone it brings | Where |
|---|---|---|
| Closed stop at -71.20. The wall behind it is 2.2 thicker now, so the rubber is {wall_x('C') + STOP_C:.1f} thick, 10 full layers | Full grip: {a1('stop', FULL)}. The old 4.3 was half a layer off and printed as 4.4 | rail/params.py |
| Thick corner of the closed end wall 0.6 farther out | Block of 29.9: {a1('corner', CLONE)}. With the thinner stop alone it would be {pc(A1['stop', CLONE]['outside_after'])} | rail/params_body.py |
| Rail groove 0.8 longer, only at the end with the window | Rail end: {a1('groove', END)}, and all rails inside the HIWIN limits fit. The wall behind the closed stop stays as it is | rail/params_body.py, parts_body.py |
| Note on the Jaw drawing: the four holes of one block +/-0.1 to each other, their middle 11.1 +/-0.1 below the finger seat | Blocks whose heads do not seat: {a1('holes', HEADS)}. Drag with preload: {a1('holes', DP)}. Height of the fingertips: {a1('holes', 'Height difference of the fingertips')} | rail/table.py |
| Four shims of the same thickness under each block, picked with a caliper | Drag with preload: {a1('shims', DP)} | build steps |
| Both racks pushed toward the thin end of the jaw | Opens less than 140: {a1('racks', OPEN)}. The other direction costs about 1 mm of opening | build steps |
| Middle of the deck 0 to 0.2 low, not more | Nose rubs on the deck: {a1('deck', NOSE_D)} | build steps |
| Motor plate tightened only while both jaws rest on their rubber | This is step 9 today. Tightened elsewhere, the full grip fails in {pc(A1['fixed', FULL]['outside_after'])} of 100 instead of {pc(A1['fixed', FULL]['outside_before'])} | build steps, say why |

Not needed: a tighter mark on the three rack threads. All three screws start in practice in every hand also with the drawing as it is (smallest usual air {S('Three rack screws start', 'B').usual[0]:.2f} mm).

## What the builder has to do

1. Measure the rails: length up to 150.5, first hole 4.0 to 5.5 from the end. Lay the rail with its longer end toward the window. With today's shells the first hole must be 4.8 to 5.2. Measure the blocks: 29.9 at most.
2. Lay a steel ruler on every rail seat. No strip of paper (0.1) may pass. Sand high spots, foil under low ones.
3. Push both rails toward the fingertips while you tighten them.
4. Push both racks toward the thin end of the jaw while you tighten them.
5. Pick four shims of the same thickness for each block. Measure them one by one, or five together.
6. Before the gear goes in, pull each jaw along its rail with a luggage scale. Up to 5 N is good (our estimate, 7.9 is the limit of the trial). More: loosen the eight screws, look for the seat, the shims or a head that does not seat.
7. Bend the deck until its middle hangs 0 to 0.2 low, never more and never high.
8. Tighten the motor plate only while the springs hold both jaws on their rubber stops. Push it toward front or rear if you like, but not along the opening. A difference of 3 mm between left and right is a wrong tooth.
9. Close the pads on a strip of paper. If it slips, sand the rubber stops, not below 1.9. They are 2.0 thick. What counts is the air between rubber and jaw when the pads touch: 0.8 as drawn.
10. Hold a steel ruler against the front sides of both fingers while you tighten the second one. If the tips still differ in height, sand the longer finger at its top.

## How sure is this

- The limits of all printed sizes are our estimate. The weakest one is the flatness of the seat as printed (0 to 0.50). One printed shell and a feeler gauge would replace it.
- The drag uses the stiffness of the blocks from the older HIWIN catalog (59 N/µm, with preload 110), 0.004 as friction and 1.5 N for the wipers, which is assumed. A cheap block can be worse inside, no calculation shows that.
- The sellers of the rails state no class. We use class C of HIWIN.
- That the gear rolls to the right place in step 9 is our reading of the build steps. The springs push with about 20 N and the loose plate holds back with a few N, we allow 0.10 mm for that. Nobody has tried it.
- The plastic wall at the longer groove is 1.8 mm or more in the CAD. The new strength calculation has the longer groove and the thicker end wall in it: the closed stop may get about 235 N. When an empty hand holds shut with the full motor it gets about 120.
""")
    open(os.path.join(HERE, 'rail_guides.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
    PICK[FULL]['B'].picture(os.path.join(OUT, 'rail_guides_stop_today.png'))
    PICK[FULL]['C'].picture(os.path.join(OUT, 'rail_guides_stop_changed.png'))
    PICK[DP]['B'].picture(os.path.join(OUT, 'rail_guides_drag_today.png'))


if __name__ == '__main__':
    import time
    t = time.time()
    rows, alone = main()
    for r in rows:
        print(f"{r['state']} {r['stack'][:52]:52s} need {r['need']:>14s} nom {r['nominal']:8.3f} worst {r['worst_lo']:8.3f} {r['worst_hi']:8.3f} usual {r['usual_lo']:8.3f} {r['usual_hi']:8.3f} out {r['outside_percent']:6.2f} {r['biggest'][:110]}")
    for r in alone:
        print(r)
    page(rows, alone)
    print(extra())
    print(round(time.time() - t), 's')
