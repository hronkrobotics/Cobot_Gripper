"""Tolerance stacks of OLGA Rail, the drive: motor, motor plate, hub, gear, two racks, shims, springs. Calculated, nothing is built or measured.

    python rail_drive.py        writes results/rail_drive.csv (all stacks), results/rail_drive_sizes.csv (every size), results/rail_drive_*.png and rail_drive.md

States of every hand:
    as printed         no coupon, no check, drawings and parts as they come
    our pages today    coupon, ruler, foil, gauge and pointer as rail/BUILD.md asks today
    with the changes   the same and the new hand work of rail_drive.md. No CAD size changes
World frame of rail/params.py: x opening, y front, z to the fingertips. Error = real minus drawn.
There is NO bearing beside the gear in this hand: the output bearing of the motor carries the hub, the two racks push the gear from both sides."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RAIL = os.environ.get('OLGA_RAIL') or os.path.join(os.path.dirname(HERE), 'rail')          # OLGA_RAIL = another copy of the folder rail/
sys.path[:0] = [HERE, RAIL]
import numpy as np                                                 # noqa: E402
import params as P                                                 # noqa: E402
from stack import MATERIALS, Stack, expansion, process, write_csv  # noqa: E402

OUT = os.path.join(HERE, 'results')
A, B, C = 'as printed', 'our pages today', 'with the changes'
EST = 'our estimate: '
n_ = lambda a, s: (-a, a, 'normal', s)
u_ = lambda a, s: (-a, a, 'uniform', s)

# ---------------------------------------------------------------- sizes that do not stand in params.py
PLAY = process('gear_play')                      # 0.04 to 0.21 along the pitch line at the right distance (KHK, module 1, grade 4)
K = 2 * math.tan(math.radians(20))               # play along the pitch line per mm of distance, 20 degree teeth
BLOCK = P.RAIL_Y - P.BLOCK_Y                      # 10 height of rail and block
STEP = round(P.RACK_GAUGE, 3)                           # 2.95 from the plate of the jaw to the back of the rack
RACK_H = 11.0                                    # 11 back of the rack to its pitch line
LEVER = P.RAIL_Z - sum(P.RACK_Z) / 2             # 16.1 the rail lies this much above the middle of the rack
RAIL_W, FACE = 9.0, P.RACK_Z[1] - P.RACK_Z[0]    # width of the rail, width of the teeth
SEAT_GROOVE = 9.25                               # params_body.py RAIL_W
MOTOR = (14, 18)                                 # arc minutes, play of the gearbox: task of the lead, maker page 18
TOOTH = 1.57                                     # one wrong tooth moves the middle of the fingers by this much
PLAY_MUST = 0.30                                 # free play at one fingertip: design/drive_study/assumptions.md, "Must"
TIR_MAX, TIR_NEW = 0.05, 0.10                    # rail/BUILD.md step 4: teeth run true within 0.05; proposed: 0.10
SH = np.arange(0, 71, 14.0)                      # places of one jaw, 0 closed to 70 open
N = 60000                                        # hands per calculation of the teeth
READ = (0.10, 0.50)                              # good free way of one jaw while the other is held (both meshes together)

ALL, SIZES, PICK = [], [], {}


def keep(s, state, name=None, note=''):
    name = name or s.name
    r = s.result
    big = '; '.join(f'{q[0]} {q[1]:.0f} %' for q in r.sensitivity[:4] if q[1] >= 1)
    ALL.append(dict(state=state, stack=name, unit=s.unit, need=s.need_text(), nominal=round(r.nominal, 3), worst_lo=round(r.worst[0], 3), worst_hi=round(r.worst[1], 3), mean=round(r.mean, 3),
                    usual_lo=round(r.usual[0], 3), usual_hi=round(r.usual[1], 3), below_percent=round(r.below, 2), above_percent=round(r.above, 2), outside_percent=round(r.outside, 2),
                    verdict=r.verdict, contributors=big, note=note))
    for q in s.csv_rows():
        SIZES.append(dict(state=state, stack=name) | q)
    PICK[name, state] = s
    return r


# ================================================================ 1. gear and racks
def teeth(state, name, need, what, shims=(1, 1), printers=1, n=N, dz=0.0, step=None):
    """what = function(d, m) with m = Mesh. The two shells are screwed together at the parting line y = 0"""
    raw = state == A
    step = step or STEP
    s = Stack(name, need, samples=n)
    for a in ('front', 'rear'):
        s.add(f'rail seat to the parting line, {a}', P.RAIL_Y + dz, 'print_height_tall', share='height of the rail seats' if printers == 1 else None)
        s.add(f'rail seat bent, {a}', 0, n_(.5, '`print_flat_150_raw`, both signs') if raw else n_(.1, '`print_flat_150_tuned`, both signs'))
        if not raw:
            s.add(f'bend of the seat before it is corrected, {a}', 0, 'print_flat_150_raw')
            s.add(f'corrected with sandpaper (minus) or foil (plus), {a}', 0, u_(.667, EST + 'sanding down to the low spot or foil up to the high spot, share of the part above 0.1'))
        s.add(f'rail seat askew over 9 mm, {a}', 0, n_(.04 if raw else .02, EST + 'one layer of foil is 0.015'))
        s.add(f'rail and block, {a}', BLOCK, 'rail_height')
        for b in (1, 2):
            s.add(f'block {b}, {a}', 0, 'rail_block_pair')
            s.add(f'back of the jaw at block {b}, {a}', 0, n_(.05, 'jaw.pdf note 11: flat within 0.1 over all, 0.05 only inside one area'))
        s.add(f'step of the jaw, {a}', step, n_(.05, 'jaw.pdf note 12'))
        s.add(f'back of the jaw not parallel, {a}', 0, 'cnc_best')
        s.add(f'shims not equal, {a}', 0, n_(.01, EST + 'rings of one pack'))
        s.add(f'rail settles, {a}', 0, (0, .01, 'uniform', 'half of `print_settle_wall`'))
    s.add('Rack Gauge', step + (.05 if raw else 0), 'print_height_own' if raw else n_(.03, 'rail/BUILD.md step 3'))
    s.add('shim', P.SHIM, 'shim_0_1')
    s.add('gap in the parting line', 0, (0, .05, 'uniform', EST + 'closed all round to the eye'))
    s.add('teeth, play at the right distance', .12, (PLAY.lo - .12, PLAY.hi - .12, 'uniform', '`gear_play`: KHK page 220, 0.04 to 0.21. The CAD draws 0.12'))
    s.add('gear off its axis', 0, (0, .12, 'uniform', EST + 'see the stack of the run-out, not adjusted') if raw else (0, (TIR_NEW if state == C else TIR_MAX) / 2, 'uniform', 'rail/BUILD.md step 4: true within 0.05, new: 0.10'))
    s.add('tooth that stands off', 0, (0, 2 * math.pi, 'uniform', 'any'))
    s.add('place where the gear comes to rest', .5, (-.5, .5, 'uniform', EST + 'anywhere in its room'))
    s.add('gear set to the middle by hand', 0, n_(.2, EST + 'half of the way between the racks, by feel'))
    s.f, s._result = (lambda d: what(d, Mesh(d, shims))), None
    return s


class Mesh:
    """distance error and play of both meshes at the places SH. Play without a gear that runs out; more = larger"""

    def __init__(self, d, shims=(1, 1)):
        self.d = d
        g = lambda k: np.asarray(d[k], float)[..., None]
        a2 = (-P.BLK_X[0] - SH) / (P.BLK_X[1] - P.BLK_X[0])             # the gear stands beside the blocks: the line through both blocks is carried on to x = 0
        a1 = 1 - a2
        bend = lambda x: (x / 75) ** 2 - 1 / 3
        q = -(a2 * bend(P.BLK_X[1] + SH) + a1 * bend(P.BLK_X[0] + SH))
        w = (19 + SH) / 86                                              # neck in the middle x 19, gauge at x -67
        self.off, self.play = [], []
        for a, k in zip(('front', 'rear'), shims):
            k = np.asarray(k, float)
            k = k[..., None] if k.ndim else k
            tilt = g(f'rail seat askew over 9 mm, {a}') / 9
            jaw = g(f'back of the jaw not parallel, {a}')
            fix = 0 if f'corrected with sandpaper (minus) or foil (plus), {a}' not in d else -np.maximum(g(f'bend of the seat before it is corrected, {a}') - .1, 0) * g(f'corrected with sandpaper (minus) or foil (plus), {a}')      # foil brings the rail nearer to the gear
            r = (fix + g(f'rail seat to the parting line, {a}') + g('gap in the parting line') / 2 + g(f'rail settles, {a}') + q * g(f'rail seat bent, {a}') - g(f'rail and block, {a}')
                 - a1 * (g(f'block 1, {a}') + g(f'back of the jaw at block 1, {a}')) - a2 * (g(f'block 2, {a}') + g(f'back of the jaw at block 2, {a}'))
                 - k * g('shim') - 1.72 * np.sqrt(k) * g(f'shims not equal, {a}')         # 1.72: two rows and two blocks, carried on to the rack
                 + (1 - w) * g(f'step of the jaw, {a}') + w * g('Rack Gauge') + LEVER * tilt + LEVER / 22 * jaw - RACK_H - P.RP)
            self.off.append(r)
            self.play.append(g('teeth, play at the right distance') + K * r - K * FACE / 2 * np.abs(tilt + jaw / 22))

    def mean(self):
        """play of one mesh when the gear stands in the middle. This does not depend on where the gear stands"""
        return (self.play[0] + self.play[1]) / 2

    def fixed(self, upto, how='own'):
        """both meshes after the motor plate is tightened. The gear found its place while the jaws moved from closed to `upto` mm of opening.
        how: own = anywhere in its room, front = its weight pulls it onto the front rack (hand on its front), hand = pushed to the middle by hand, jaws closed"""
        d, g = self.d, lambda k: np.asarray(self.d[k], float)[..., None]
        out = K * g('gear off its axis') * np.cos(g('tooth that stands off') + SH / P.RP)
        a, b = self.play[0] - out, self.play[1] + out
        m = SH <= upto / 2 + 1
        hi, lo = a[..., m].min(-1), -b[..., m].min(-1)
        if how == 'hand':
            y = (a[..., 0] - b[..., 0]) / 2 + K * np.asarray(d['gear set to the middle by hand'])
        else:
            y = np.where(hi > lo, lo + (hi - lo) * (1 if how == 'front' else np.asarray(d['place where the gear comes to rest'])), (hi + lo) / 2)
        y = y[..., None]
        y = np.clip(y, -.3 * K, .3 * K)
        return a - y, b + y


def rule(d, start, err):
    """shims after the trial of BUILD.md step 6 with the free way of one jaw: start with `start` shims (front, rear), one jaw changes at a time, at most two shims on a screw"""
    way = [2 * Mesh(d, ((k + 1) // 2, k // 2)).mean().min(-1) for k in range(5)]
    way = np.array(way) + err
    k = np.full(err.shape, sum(start))
    for _ in range(4):
        now = way[k, np.arange(k.size)]
        k = np.where((now > READ[1]) & (k < 4), k + 1, np.where((now < READ[0]) & (k > 0), k - 1, k))
    return k


def grab(s):
    """all random hands of a stack"""
    box = {}
    s.f, s._result = (lambda d: (box.update(d) if np.shape(d['shim']) == (s.samples,) else None, np.asarray(d['shim'], float))[1]), None
    s.result
    return box


def drive(F):
    for st in (A, B):
        s = teeth(st, 'Distance of gear and rack, error of one side, one shim', (round(-PLAY.lo / K, 3), round((PLAY.hi - PLAY.lo) / K, 3)), lambda d, m: m.off[0].mean(-1))
        keep(s, st, note='limits: teeth with the least play still turn, teeth with the usual play stay below 0.21')
        for k in (0, 1, 2):
            s = teeth(st, f'Play of one mesh at the tightest place, {k} shim{"" if k == 1 else "s"} on each screw, gear free in the middle', (0, None), lambda d, m: m.mean().min(-1), (k, k))
            keep(s, st)
    s = teeth(B, 'Play of one mesh at the tightest place, 1 shim, each shell from another printer', (0, None), lambda d, m: m.mean().min(-1), printers=2)
    keep(s, B)
    both = lambda upto, how='own': (lambda d, m: np.minimum(*[q.min(-1) for q in m.fixed(upto, how)]))
    keep(teeth(A, 'Tightest tooth over the whole stroke, 1 shim, motor plate tightened', (0, None), both(40)), A, note='gear found its place between 0 and 40 mm of opening')
    keep(teeth(B, 'Tightest tooth over the whole stroke, 1 shim, motor plate tightened', (0, None), both(40)), B, note='gear found its place between 0 and 40 mm of opening')
    keep(teeth(B, 'Tightest tooth, the same with no shim', (0, None), both(40), (0, 0)), B)
    keep(teeth(B, 'Tightest tooth, the same, but the weight of the motor pulls the gear onto the front rack', (0, None), both(40, 'front')), B, note='step 9 lays the hand on its front')
    keep(teeth(C, 'Tightest tooth, the same, motor plate pushed half way by hand before it is tightened', (0, None), both(40, 'hand')), C, note='off the middle by 0.2 at most, our estimate')
    for nm, st, w in (('front', B, 'but the weight of the motor pulls the gear onto the front rack'), ('hand', C, 'motor plate pushed half way by hand before it is tightened')):
        F['hard_' + nm] = 100 * float((PICK['Tightest tooth, the same, ' + w, st].result.values < -.03).mean())
    F['fixed_100'] = teeth(B, 'x', (0, None), both(100)).result.outside
    F['fixed_140'] = teeth(B, 'x', (0, None), both(140)).result.outside
    s = PICK['Tightest tooth over the whole stroke, 1 shim, motor plate tightened', B]
    F['fixed_hard'] = 100 * float((s.result.values < -.03).mean())

    # which shims do real hands need, and is the drawn distance right? seat = the print makes both rail seats lower or higher than our table says
    F['shims'], F['try'] = {}, {}
    err = np.random.default_rng(7).normal(0, .033, N)                    # reading of a caliper on two jaws that are held by hand, our estimate +/-0.10

    def after(d, start):
        k = rule(d, start, err)
        m = Mesh(d, ((k + 1) // 2, k // 2))
        j, fix = m.mean(), np.minimum(*[q.min(-1) for q in m.fixed(40, 'hand')])
        return dict(share=[100 * float((k == i).mean()) for i in range(5)], play=j.mean(-1), least=j.min(-1), jam=100 * float((j.min(-1) < 0).mean()), fix=100 * float((fix < 0).mean()),
                    hard=100 * float((fix < -.03).mean()), keep=100 * float((k == sum(start)).mean()), loose=100 * float((2 * j.min(-1) > READ[1]).mean()))
    for st in (A, B, C):
        d = grab(teeth(st, 'x', (None, None), None))
        for start in ((0, 0), (1, 1)):
            F['shims'][st, start] = after(d, start)
        F['way', st] = {k: 2 * Mesh(d, (k, k)).mean().min(-1) for k in (0, 1, 2)}
    for step in (STEP, STEP - .1):
        for dz in (-.1, 0, .1):
            d = grab(teeth(B, 'x', (None, None), None, step=step, dz=dz))
            F['try'][round(step, 3), dz] = after(d, (1, 1)) | dict(one=100 * float((Mesh(d).mean().min(-1) < 0).mean()))

    # play at one fingertip
    H = P.TIP_Z - P.RAIL_Z
    for st, nm, need, power in ((A, 'Free play at one fingertip, springs do not press, 1 shim', (0, PLAY_MUST), 0), (B, 'Free play at one fingertip, springs do not press, 1 shim', (0, PLAY_MUST), 0)):
        s = teeth(st, nm, need, lambda d, m: np.maximum(m.mean().mean(-1), 0) + d['play of the gearbox'] * math.pi / 10800 * P.RP + d['play of the blocks'] * 2 * H / 40)
        s.add('play of the gearbox', 0, (*MOTOR, 'uniform', 'CubeMars: 18 arc minutes, 14 is the lower guess of the lead'), unit='arc minutes')
        s.add('play of the blocks', 0, 'rail_play')
        keep(s, st)
    q = F['shims'][C, (1, 1)]
    rng = np.random.default_rng(8)
    tip = np.maximum(q['play'], 0) + rng.uniform(*MOTOR, N) * math.pi / 10800 * P.RP + rng.uniform(0, .010, N) * 2 * H / 40
    F['tip_rule'], F['tip_over'] = tip, 100 * float((tip > PLAY_MUST).mean())
    s = Stack('Free play at one fingertip, springs press', (0, PLAY_MUST))
    s.add('play of the blocks', 0, 'rail_play', gain=2 * H / 40)
    keep(s, B, note='pull outward below the spring force, then teeth and gearbox do not move')

    # drift after the shims are set
    p = 1e-6 * (P.RAIL_Y * np.array(MATERIALS['PET-CF up'] if isinstance(MATERIALS['PET-CF up'], (tuple, list)) else (MATERIALS['PET-CF up'],) * 2, float)
                - (BLOCK + P.SHIM + RACK_H + P.RP) * 11.7 + STEP * 23.6)
    s = Stack('Play of one mesh, change after the trial (warm, damp, settled)', (-PLAY.lo, None))
    s.add('body warmer than on the bench, K', 0, (-10, 35, 'uniform', 'room 10 to 25 °C at rest, 60 °C at the motor'), gain=K * float(np.mean(p)), unit='K')
    s.add('PET-CF takes up water, %', 0, tuple(process('print_water_up'))[:4], gain=K * P.RAIL_Y / 100, unit='%')
    s.add('plastic under the rail creeps', 0, (0, .03, 'uniform', EST + '0.3 % of the 5.8 behind the rail and of the layers in front, over a year'), gain=K)
    s.add('teeth and blocks wear in', 0, (0, .02, 'uniform', EST + 'no figure published'), gain=1)
    keep(s, B)


# ================================================================ 2. can the gear reach the middle
def room():
    for st in (A, B):
        s = Stack('Motor plate: way left on its screws after the gear has found the middle', (0, None))
        s.add('half of the play, notch', P.MP_NOTCH, (-.05, .05, 'normal', 'half of `laser_size`'))
        s.add('half of the play, screw M3', 1.5, (-.065, -.01, 'normal', 'ISO 965 6g: 2.87 to 2.98'))
        for a in ('front', 'rear'):
            s.add(f'rail seat {a}', 0, 'print_height_own')
            s.add(f'rail, block, jaw, rack {a}', 0, n_(.07, 'rail_height and jaw.pdf note 12, added as squares'))
            s.add(f'nut slot {a}', 0, 'print_height_own')
        s.add('motor ring: holes of the plate', 0, 'laser_pos')
        s.add('motor ring: circle 47.5', 0, 'motor_circle_47')
        s.add('motor: disc to ring', 0, u_(.1, 'half of `motor_runout`'))
        s.add('hub in the disc', 0, n_(.05, EST + 'boss play and holes 2.8 on M2.5'))
        s.chain(lambda d: d['half of the play, notch'] - d['half of the play, screw M3']
                - np.abs((d['rail seat front'] - d['rail seat rear'] - d['rail, block, jaw, rack front'] + d['rail, block, jaw, rack rear']) / 2 - (d['nut slot front'] - d['nut slot rear']) / 2
                         - d['motor ring: holes of the plate'] - .3 * d['motor ring: circle 47.5'] - d['motor: disc to ring'] - d['hub in the disc']))
        keep(s, st)


# ================================================================ 3. left and right
def middle(F):
    for st in (A, B, C):
        nm = 'Middle of the fingers to the gear, closed'
        s = Stack(nm, (-.5, .5))
        for a, g in (('right', .5), ('left', -.5)):
            s.add(f'rack: teeth to holes, {a}', 0, 'cnc_m_30', gain=g)
            s.add(f'rack slips on its screws, {a}', 0, u_(.25, 'hole 3.5 on M3') if st != C else n_(.05, 'new in step 3: both racks pushed toward the thin end of the jaw before the screws are tightened'), gain=g)
            s.add(f'jaw: threads to the groove, {a}', 0, 'cnc_pos', gain=g)
            s.add(f'finger and pad, {a}', 0, 'tpu_all', gain=g)
            s.add(f'finger on its key, {a}', 0, n_(.11, 'groove 6.05, key 5.9, `print_face_tuned`'), gain=g)
        keep(s, st)
    for st in (A, B):
        s = Stack('Difference left and right to the body, closed, before it is set', (-TOOTH, TOOTH))
        for a, g in (('right', .5), ('left', -.5)):
            s.add(f'rack: teeth to holes, {a}', 0, 'cnc_m_30', gain=2 * g)
            s.add(f'rack slips on its screws, {a}', 0, u_(.25, 'hole 3.5 on M3'), gain=2 * g)
            s.add(f'jaw: threads to the groove, {a}', 0, 'cnc_pos', gain=2 * g)
            s.add(f'end of the head, {a}', 0, 'print_face_raw' if st == A else 'print_face_tuned', gain=2 * g)
        s.add('motor plate on its screws', 0, u_(.30, 'notch 3.6 on M3'), gain=2)
        s.add('motor: disc to ring', 0, u_(.1, 'half of `motor_runout`'), gain=2)
        keep(s, st, note='one wrong tooth gives 3.14')
    for st in (A, B):
        s = Stack('Middle of the fingers to the axis of the robot', (-1.0, 1.0))
        if st == A:
            for a, g in (('right', .5), ('left', -.5)):
                s.add(f'rack: teeth to holes, {a}', 0, 'cnc_m_30', gain=g)
                s.add(f'rack slips on its screws, {a}', 0, u_(.25, 'hole 3.5 on M3'), gain=g)
                s.add(f'jaw: threads to the groove, {a}', 0, 'cnc_pos', gain=g)
            s.add('motor plate on its screws', 0, u_(.30, 'notch 3.6 on M3, not set'))
        else:
            s.add('set with a caliper, left and right equal', 0, n_(.15, EST + 'read to 0.1 on two printed ends, half of the difference counts'))
            s.add('ends of the head', 0, 'print_face_tuned', gain=.707)
        for a, g in (('right', .5), ('left', -.5)):
            s.add(f'finger and pad, {a}', 0, 'tpu_all', gain=g)
        s.add('foot on the robot plate', 0, u_(.2, 'common/olga_shared.py: skirt with 0.2 of play'))
        s.add('robot plate on the robot', 0, 'flange_circle')
        keep(s, st, note='the tool point is measured on the robot, so this is a check only')


def opening():
    s = Stack('Opening at 140 against the angle of the motor, zero set closed', (-.5, .5))
    for a in ('right', 'left'):
        s.add(f'rack, all pitches, {a}', 0, 'rack_pitch')
        s.add(f'gear, all pitches, {a}', 0, n_(.05, EST + 'class 9 for 24 teeth, as `gear_runout`'))
    s.add('gear and racks warmer than when the zero was set, K', 0, (-10, 35, 'uniform', 'room 10 to 25 °C at rest, 60 °C at the motor'), gain=140 * 11.7e-6, unit='K')
    s.add('error of the gearbox and of the encoder', 0, n_(.1, EST + '0.24 degrees at the output, CubeMars gives no figure'))
    keep(s, B, note='the need is our choice. The gear that runs out moves both fingers the same way, so it does not count here. The springs keep the play on one side')


# ================================================================ 4. motor, hub, gear
def turning(F):
    h = P.HUB
    boss, stem = 2 * h['boss'][0], 2 * h['stem']
    for st in (A, B):
        s = Stack('Hub boss in the recess of the motor, play', (.02, .12))
        s.add('recess', 15.0, 'motor_recess_raw' if st == A else 'motor_recess_tuned')
        s.add('boss', boss, 'cnc_best', gain=-1)
        keep(s, st)
    s = Stack('Gear on the hub, glue gap across', (0, .15))
    s.add('bore of the gear 12 H7', 12.0, (0, .018, 'normal', 'JLCMC drawing: H7'))
    s.add('stem', stem, 'cnc_best', gain=-1)
    keep(s, B, note='Loctite 638 fills up to 0.25 (Henkel)')
    ang = ('motor', 'lean', 'boss', 'stem', 'glue', 'teeth')

    def add(s, st):
        s.add('motor, run-out of the recess', 0, 'motor_runout')
        s.add('motor disc and hub lean', 0, (0, .03, 'uniform', EST + '0.05 over the 27 of the screw circle, 8.8 up to the middle of the teeth'))
        s.add('play of the boss', 15.0 - boss, n_(.04, '`motor_recess_tuned` and `cnc_best`, added as squares') if st == A else n_(.02, 'rail/BUILD.md step 4: 0.04 to 0.08'))
        s.add('stem to boss of the hub', 0, 'cnc_runout' if st == A else (0, .03, 'uniform', 'hub.pdf note 7'))
        s.add('glue gap', 12.009 - stem, n_(.02, 'see the stack of the glue gap'))
        s.add('teeth of the gear', 0, 'gear_runout')
        for a in ang:
            s.add(f'direction, {a}', 0, (0, 2 * math.pi, 'uniform', 'any'))
        return s

    def ecc(d, boss=True):
        x = y = 0
        for a, k in zip(ang, ('motor, run-out of the recess', 'motor disc and hub lean', 'play of the boss', 'stem to boss of the hub', 'glue gap', 'teeth of the gear')):
            if a == 'boss' and not boss:
                continue
            r = np.maximum(d[k], 0) / 2
            x, y = x + r * np.cos(d[f'direction, {a}']), y + r * np.sin(d[f'direction, {a}'])
        return np.hypot(x, y)
    for st in (A, B):
        s = add(Stack('Gear runs out over one turn, pointer reading, hub not moved to the middle', (0, TIR_MAX)), st)
        s.chain(lambda d: 2 * ecc(d))
        keep(s, st)
    s = add(Stack('Gear runs out over one turn, hub pushed to the middle as far as its play lets it', (0, TIR_MAX)), B)
    s.chain(lambda d: 2 * np.maximum(ecc(d, False) - np.maximum(d['play of the boss'], 0) / 2, 0))
    keep(s, B)
    s = add(Stack('Gear runs out over one turn, best of the three places of the hub, then pushed', (0, TIR_NEW)), C)

    def best(d):
        v = []
        for t in (0, 2 * math.pi / 3, 4 * math.pi / 3):
            q = dict(d)
            for a in ('stem', 'glue', 'teeth'):
                q[f'direction, {a}'] = d[f'direction, {a}'] + t
            v.append(2 * np.maximum(ecc(q, False) - np.maximum(d['play of the boss'], 0) / 2, 0))
        return np.minimum(np.minimum(v[0], v[1]), v[2])
    s.chain(best)
    keep(s, C)
    v = PICK['Gear runs out over one turn, hub pushed to the middle as far as its play lets it', B].result.values
    F['tir'] = {x: 100 * float((v > x).mean()) for x in (TIR_MAX, TIR_NEW)}
    F['tir_best'] = 100 * float((s.result.values > TIR_MAX).mean())


# ================================================================ 5. gaps along the axis
def axial(F):
    disc = P.M_DISC - P.M_RING
    for st in (A, B):
        raw = st == A
        up = 0 if raw else (SEAT_GROOVE - RAIL_W) / 2

        def gap(name, nominal, need, up=up, rail=1):
            s = Stack(name, need)
            s.add('gap in the CAD', nominal + rail * up, (-1e-4, 1e-4, 'uniform', 'params.py' + ('' if raw else ', rail pushed 0.125 to the fingertips, BUILD.md step 2')))
            if rail:
                s.add('groove of the rail above the motor plate', 0, 'print_pos').add('shrinkage on 26.5', 0, 'print_scale_raw' if raw else 'print_scale_tuned', length=P.RAIL_Z + 4.6 - P.MP_TOP)
                if raw:
                    s.add('rail in its groove', 0, u_(.125, 'groove 9.25, rail 9.0'))
                s.add('side size of the blocks', 0, 'rail_side')
            return s
        plate = lambda s, g=1: s.add('motor plate, thickness', 0, 'sheet_3', gain=g).add('motor: disc above the ring', 0, 'motor_small', gain=-g)
        s = gap('Rack above the screw heads in the motor plate', P.RACK_Z[0] - P.MP_TOP - .20, (.1, None))
        s.add('jaw: block holes to its lower face', 0, 'cnc_m_30', gain=-1)
        s.add('rack 10 wide', 0, (-.27, 0, 'normal', 'KHK page 220, 9 to 10 wide, before hardening'), gain=-1)
        s.add('heads stand proud 0.10 to 0.30', 0, n_(.10, 'DIN 7991 head and countersink 5.0 +/-0.1'), gain=-1)
        s.add('motor plate not flat', 0, (0, .225, 'uniform', 'half of `sheet_flat_90_raw`') if raw else (0, .05, 'uniform', 'half of `sheet_flat_90_tuned`'), gain=-1)
        keep(s, st)
        s = plate(gap('Rack above the flange of the hub', P.RACK_Z[0] - P.HUB_Z[1], (.1, None)))
        s.add('jaw: block holes to its lower face', 0, 'cnc_m_30', gain=-1)
        s.add('rack 10 wide', 0, (-.27, 0, 'normal', 'KHK page 220, 9 to 10 wide, before hardening'), gain=-1)
        s.add('hub, flange', 0, 'cnc_m_6', gain=-1)
        keep(s, st)
        s = plate(gap('Nose above the turning gear', P.NOSE['step'][1] - P.RACK_Z[1], (.1, None)))
        s.add('jaw: block holes to the nose screws', 0, 'cnc_m_30')
        s.add('inserts of the nose', 0, 'insert_pos', gain=.707)
        s.add('nose, lower face', 0, 'print_face_raw' if raw else 'print_face_tuned', gain=-1)
        s.add('hub and gear, height', 0, n_(.14, 'two times `cnc_m_6`, added as squares'), gain=-1)
        keep(s, st)
        # spring: fixed end in the end wall, moving end in the nose. The gear stands at x = 0: 28 % (closed) to 57 % (open) of the way
        w = P.SPR_MOV_X / P.SPR_L
        s = plate(gap('Thick spring above the turning gear', P.SPR_Z - P.SPR['K44']['od'] / 2 - P.RACK_Z[1], (.1, None), up=up * (1 - w)))
        s.add('hole in the end wall, 17.7 above the plate', 0, 'print_pos', gain=w)
        s.add('screws and inserts of the two plugs', 0, n_(.2, 'insert_pos and head in its cone, added as squares'), gain=math.hypot(w, 1 - w))
        s.add('spring on the plug, off the middle', 0, n_(.1, EST + 'core 10.3 in a coil of 10.31'))
        s.add('jaw: block holes to the nose screws', 0, 'cnc_m_30', gain=1 - w)
        s.add('outside of the spring', 0, 'spring_ext_od', gain=-.5)
        s.add('sag', 0, (.10, .16, 'uniform', 'calculated, bom/fit/rail.md'), gain=-1)
        s.add('hub and gear, height', 0, n_(.14, 'two times `cnc_m_6`, added as squares'), gain=-1)
        keep(s, st)
        s = gap('Thick spring below the deck', P.DECK_Z[0] - P.SPR_Z - P.SPR['K44']['od'] / 2, (0, None), up=-up * .5, rail=1)
        s.add('screws and inserts of the two plugs', 0, n_(.2, 'insert_pos and head in its cone, added as squares'), gain=.707)
        s.add('outside of the spring', 0, 'spring_ext_od', gain=-.5)
        s.add('deck hangs', 0, 'sheet_flat_156' if raw else (.0, .3, 'uniform', 'deck.pdf and BUILD.md step 8: a little low'), gain=-1)
        keep(s, st, note='a light rub does no harm')
        s = Stack('Teeth in contact, width', (9.0, None)).add('motor plate, thickness', 0, 'sheet_3').add('motor: disc above the ring', 0, 'motor_small')
        s.add('rack higher than the gear', up, 'print_pos').add('jaw: block holes to its lower face', 0, 'cnc_m_30').add('side size of the blocks', 0, 'rail_side')
        s.add('rack 10 wide', FACE, (-.27, 0, 'normal', 'KHK page 220')).add('gear and hub, height', 0, n_(.14, 'two times `cnc_m_6`, added as squares'))
        s.chain(lambda d: np.minimum(FACE + d['gear and hub, height'] - d['motor plate, thickness'] + d['motor: disc above the ring'], FACE + d['rack higher than the gear'] - d['jaw: block holes to its lower face'] + d['side size of the blocks'])
               - np.maximum(d['gear and hub, height'] - d['motor plate, thickness'] + d['motor: disc above the ring'],
                            FACE + d['rack higher than the gear'] - d['jaw: block holes to its lower face'] + d['side size of the blocks'] - d['rack 10 wide']))
        keep(s, st)


# ================================================================ 6. springs
G = 79300.0                                      # shear modulus of spring steel, as rail/calc.py
COIL = .5                                        # coils: cut by counting, turned on the plug to its shoulder


def rate(k):
    q = P.SPR[k]
    D = q['od'] - q['d']
    return G * q['d'] ** 4 / (8 * D ** 3 * (q['active'] / q['d']))


def held(k):
    return 2 * P.PLUG['turns'] * P.PLUG['p1' if k == 'K44' else 'p2'] + (0 if k == 'K44' else 2 * P.PLUG['l1'])


def pull(d, k, o, a=''):
    """force of one spring at opening o. The stock is the same for both jaws, only the cutting is different"""
    q = P.SPR[k]
    n0 = q['active'] / q['d']
    n = n0 + d[f'{k}: coils{a}']
    ext = d['length between the plugs' + a] + o / 2 - held(k) - n * q['d']
    return q['fi'] * (1 + d[f'{k}: preload %'] / 100) + rate(k) * (1 + d[f'{k}: rate %'] / 100) * n0 / n * ext


def springs(F):
    tor = lambda k, f: 8 * f * (P.SPR[k]['od'] - P.SPR[k]['d']) / (math.pi * P.SPR[k]['d'] ** 3)

    def fill(s, two=False):
        for k in ('K44', 'K17'):
            s.add(f'{k}: rate %', 0, tuple(process('spring_rate'))[:4], unit='%')
            s.add(f'{k}: preload %', 0, n_(10, '`spring_rate`, the same limit for the force'), unit='%')
        for a in ((' right', ' left') if two else ('',)):
            s.add('length between the plugs' + a, P.SPR_L, n_(.35, 'shell, jaw and nose along x: `print_scale_tuned` on 104, `print_xy_tuned`, `cnc_m_120`'))
            for k in ('K44', 'K17'):
                s.add(f'{k}: coils{a}', 0, n_(COIL, EST + 'counted, cut and turned on to half a coil'), unit='coils')
        return s
    fine = .15
    F0 = {o: sum(P.SPR[k]['fi'] + rate(k) * (P.SPR_L + o / 2 - held(k) - P.SPR[k]['active']) for k in ('K44', 'K17')) for o in (0, 70, 140)}
    F['spring'] = F0
    for o, nm in ((0, 'closed'), (140, 'open 140 mm')):
        s = fill(Stack(f'Spring force of one jaw, {nm}', (round(F0[o] * (1 - fine), 1), round(F0[o] * (1 + fine), 1)), 'N'))
        s.chain(lambda d, o=o: pull(d, 'K44', o) + pull(d, 'K17', o))
        keep(s, B, note='T01 line B6 and B7: 15 % off is fine')
    s = fill(Stack('Grip left on the pads after friction, no power, closed, one finger', (5, None), 'N'))
    s.add('friction of the rails of one jaw', 1.5, n_(.5, 'rail/calc.py line 22: 1 to 2 N, assumed there'), unit='N').add('friction of the motor', .1, (-.05, .05, 'uniform', EST + 'CubeMars gives 0.1 N m without a limit'), unit='N m')
    s.chain(lambda d: pull(d, 'K44', 0) + pull(d, 'K17', 0) - d['friction of the rails of one jaw'] - d['friction of the motor'] * 500 / P.RP)
    keep(s, B, note='5 N: the least that keeps the teeth pressed to one side, dev/tests/protocols/3')
    for o in (0, 140):
        s = fill(Stack(f'Spring force, right jaw minus left jaw, {"closed" if o == 0 else "open"}', (-1.5, 1.5), 'N'), True)
        s.chain(lambda d, o=o: sum(pull(d, k, o, ' right') - pull(d, k, o, ' left') for k in ('K44', 'K17')))
        keep(s, B, note='1.5 N is the friction of one jaw: below that nobody feels it. The gear shares the force between the jaws anyway')
    for k, room in (('K44', 10), ('K17', 10)):
        s = fill(Stack(f'{"Thick" if k == "K44" else "Thin"} spring {k}, stretched when closed', (0, None), 'mm'))
        s.chain(lambda d, k=k: d['length between the plugs'] - held(k) - P.SPR[k]['active'] - d[f'{k}: coils'] * P.SPR[k]['d'])
        keep(s, B, note='more than 0: never loose, the coils never touch')
    for k, top in (('K44', 40), ('K17', 22)):
        s = fill(Stack(f'{"Thick" if k == "K44" else "Thin"} spring {k}, pull at the open rubber stop', (None, top), 'N'))
        s.chain(lambda d, k=k: pull(d, k, 141.6))
        keep(s, B, note='141.6 = rubber stop met at 140.6 and pressed by 0.5 on each side')
    SUT = 1783 / P.SPR['K44']['d'] ** .19
    F['tau44'] = tor('K44', PICK['Thick spring K44, pull at the open rubber stop', B].result.worst[1]) / SUT * 100


# ================================================================ pictures and page
def panels(path, title, sub, rows, lim, xlabel, top):
    """the same bars three times, one row for each way of building"""
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    ink, grey, blue, red = '#191919', '#666666', '#257de0', '#ec4647'
    fig = Figure(figsize=(8, 1.35 + 1.25 * len(rows)), facecolor='white')
    FigureCanvasAgg(fig)
    h = fig.get_figheight()
    fig.text(.05, 1 - .28 / h, title, fontsize=13, fontweight='bold', color=ink, va='center')
    fig.text(.05, 1 - .56 / h, sub, fontsize=10, color=grey, va='center')
    a = min(0, *[np.percentile(v, .1) for _, v in rows])
    edges = np.arange(math.floor(a / .01) * .01, top + .005, .01)
    for i, (name, v) in enumerate(rows):
        ax = fig.add_axes([.05, (.55 + 1.25 * (len(rows) - 1 - i)) / h, .92, .85 / h])
        n, _ = np.histogram(v, edges)
        m = (edges[1:] + edges[:-1]) / 2
        bad = (m < lim[0]) | (m > lim[1])
        ax.bar(m, n, .008, color=np.where(bad, red, blue))
        for x in lim:
            if edges[0] < x < edges[-1]:
                ax.axvline(x, color=ink, lw=1)
        out = 100 * float(((v < lim[0]) | (v > lim[1])).mean())
        ax.text(.995, 1.02, f'{name}: {out:.0f} of 100 outside', transform=ax.transAxes, ha='right', va='bottom', fontsize=10, color=ink)
        ax.set_xlim(edges[0], edges[-1])
        ax.set_yticks([])
        for q in ('left', 'right', 'top'):
            ax.spines[q].set_visible(False)
        ax.spines['bottom'].set_color('#c4c4c4')
        ax.tick_params(colors=grey, labelsize=9, labelbottom=i == len(rows) - 1)
    ax.set_xlabel(xlabel, color=grey, fontsize=10)
    fig.savefig(path, dpi=130)


def page(F):
    f2 = lambda v: f'{0 if abs(v) < .005 else v:.2f}'
    span = lambda a, b: f'{f2(a)} to {f2(b)}'
    q = {(x['stack'], x['state']): x for x in ALL}

    def share(x):
        return 'under 0.1' if x < .05 else f'{x:.1f}' if x < 10 else f'{x:.0f}'
    names = list(dict.fromkeys(x['stack'] for x in ALL))
    rows = []
    for n in names:
        for st in (A, B, C):
            x = q.get((n, st))
            if x:
                rows.append(f"| {n} | {st} | {x['need']}, {x['unit']} | {f2(x['nominal'])} | {span(x['worst_lo'], x['worst_hi'])} | {span(x['usual_lo'], x['usual_hi'])} | {share(x['outside_percent'])} | {x['verdict']} | {'; '.join(x['contributors'].split('; ')[:2])} |")
    s0, s1, T = F['shims'][C, (0, 0)], F['shims'][C, (1, 1)], F['try']
    t1 = q['Play of one mesh at the tightest place, 1 shim on each screw, gear free in the middle', B]
    tip, sp = q['Free play at one fingertip, springs do not press, 1 shim', B], q['Free play at one fingertip, springs press', B]
    fw, fh = q['Tightest tooth, the same, but the weight of the motor pulls the gear onto the front rack', B], q['Tightest tooth, the same, motor plate pushed half way by hand before it is tightened', C]
    op, run = q['Opening at 140 against the angle of the motor, zero set closed', B], q['Gear runs out over one turn, best of the three places of the hub, then pushed', C]
    boss, boss0 = q['Hub boss in the recess of the motor, play', B], q['Hub boss in the recess of the motor, play', A]
    mid, mid0 = q['Middle of the fingers to the gear, closed', C], q['Middle of the fingers to the gear, closed', B]
    dif = q['Difference left and right to the body, closed, before it is set', B]
    gs, gd = q['Thick spring above the turning gear', B], q['Thick spring below the deck', B]
    gs0, gd0 = q['Thick spring above the turning gear', A], q['Thick spring below the deck', A]
    c, o = q['Spring force of one jaw, closed', B], q['Spring force of one jaw, open 140 mm', B]
    grip = q['Grip left on the pads after friction, no power, closed, one finger', B]
    d0, d1 = q['Spring force, right jaw minus left jaw, closed', B], q['Spring force, right jaw minus left jaw, open', B]
    k44, k17 = q['Thick spring K44, pull at the open rubber stop', B], q['Thin spring K17, pull at the open rubber stop', B]
    e44, e17 = q['Thick spring K44, stretched when closed', B], q['Thin spring K17, stretched when closed', B]
    dr = q['Play of one mesh, change after the trial (warm, damp, settled)', B]
    way = F['way', B]
    pct = lambda v, a: np.percentile(v, a)
    tr = '\n'.join(f"| {st:.2f} | {dict([(-.1, '0.1 lower'), (0, 'as our table'), (.1, '0.1 higher')])[dz]} | {share(v['one'])} | {share(v['jam'])} | {share(v['loose'])} |" for (st, dz), v in T.items())
    text = f"""# OLGA Rail, the drive: how the errors add up

> **Status: calculated.** Nothing is built and nothing is measured. The limits come from [process.json](process.json), most limits of printed parts are our estimate.

This page follows the drive of the Rail: motor, motor plate, hub, gear, two racks, shims and springs. It says which gaps stay open when every part is a little off, and what you must do by hand. All numbers come from [rail_drive.py](rail_drive.py), the way of counting is on the [first page](README.md#how-the-calculation-works). Sizes in mm, forces in N.

There is no extra bearing beside the gear in this hand. The bearing in the motor carries the hub, and the two racks push the gear from both sides.

## In short

1. **The drawing can stay as it is.** The numbers ask for no new CAD size in the drive.
2. **The teeth will be loose more often than tight.** With one shim on each screw {share(t1['outside_percent'])} of 100 hands jam. The usual play of one mesh is {span(t1['usual_lo'], t1['usual_hi'])}. The springs take this play away in use.
3. **Measure the play with a caliper, do not guess it.** Then {s1['share'][2]:.0f} of 100 hands keep one shim on each screw, {s1['share'][3]:.0f} get a second one on one jaw, {s1['share'][4]:.0f} on both jaws, and {s1['share'][0] + s1['share'][1]:.0f} lose shims.
4. **The gear will not run true within 0.05 in every hand.** {F['tir'][.05]:.0f} of 100 hands miss this, also when the hub is pushed to the middle. 0.10 is good enough.
5. **The springs are fine.** They never go loose and never touch the limit of the pull test in normal use.

![Free way of one jaw](results/rail_drive_shims.png)

## What the builder does

**Step 3, racks.** Push both racks the same way before you tighten their screws: toward the thin end of the jaw, away from the finger. Then the play in the screw holes moves both fingers by the same amount and the middle stays. The other direction would also keep the middle, but the racks would meet the open rubber stops 0.5 earlier, and the hand would not open to 140, see [rail_guides.md](rail_guides.md). Off the middle: {f2(mid['usual_hi'])} at most instead of {f2(mid0['usual_hi'])}.

**Step 4, gear.** Measure the recess of the motor before you order the hub. Ordered blind, {share(boss0['outside_percent'])} of 100 hubs do not fit well, after measuring {share(boss['outside_percent'])}. Then turn the gear once against a pointer. A swing of 0.10 is good. More than that: loosen the three hub screws all the way, turn the hub by one third, try all three places and keep the best one. Push the hub to the middle while you tighten. {share(run['outside_percent'])} of 100 hands still stay above 0.10. They work, but feel for a hard spot in step 6.

**Step 6, play of the teeth.** Springs out. Leave the four screws of the motor plate one turn loose, open and close the hand five times, then tighten them. A loose plate lets the gear roll along by up to 0.3 each way, and the caliper would read up to 1.2 too much. Now hold one jaw still. Push the other one to and fro with about 1.5 kg, so that the gear turns along: the motor alone brakes with about {0.1 * 1000 / P.RP:.0f} N, and a soft push would find only half of the play. Read the free way with the caliper. Do it nearly closed, half open and nearly open, and take the smallest value. Fully closed, the pads touch and hide the play.

| Smallest free way | What to do |
|---|---|
| under {READ[0]:.2f} | take the eight shims of ONE jaw out, measure again |
| {READ[0]:.2f} to {READ[1]:.2f} | good |
| over {READ[1]:.2f} | one more shim on the eight screws of ONE jaw, measure again. Over {READ[1] + P.SHIM * K:.2f}: of both jaws at once. Never more than two on a screw |

One shim on one jaw changes the reading by {P.SHIM * K:.2f}. The gear finds the middle, so it does not matter which jaw you take. A shim always goes on all eight screws of a jaw. You can also start without shims: {s0['share'][0]:.0f} of 100 hands are then good at once, with one shim on each screw {s1['share'][2]:.0f}.

**Step 9, motor plate.** The gear finds its place while you pull the jaws open to 40. But the hand lies on its front then, and the weight of the motor pulls the gear onto the front rack. If it stays there, the teeth touch somewhere in {share(fw['outside_percent'])} of 100 hands, in {share(F['hard_front'])} of 100 by more than 0.03. So push the motor plate to the rear, let it back, feel its whole way (about half a millimeter), hold it half way and tighten. Then {share(fh['outside_percent'])} of 100 hands touch, {share(F['hard_hand'])} of 100 by more than 0.03. Look at the first slow motor run over the whole way. If it goes heavy at one place: loosen the four screws one turn, set the plate again, tighten.

**Step 7, springs.** Count the coils of all four pieces, do not measure their length. Half a coil more or less is fine. Cut both thick pieces from one length and both thin pieces from one length: then left and right pull alike.

## What matters most

**Distance of gear and rack.** The height of the two rail seats in the printed shells makes about half of the spread, the teeth themselves most of the rest. Sandpaper and foil in step 2 also move the rail, that is in the numbers. Nobody has published how high PET-CF prints come out, so we tried both directions. We also tried a drawing with the racks 0.1 nearer to the gear:

| Step of the jaw | Rail seats of the print | Jam with one shim, of 100 | Jam after the shim rule, of 100 | Still looser than {READ[1]:.2f}, of 100 |
|---|---|---|---|---|
{tr}

With the drawn 2.95 only {share(T[STEP, -.1]['jam'])} of 100 hands jam after the rule when the print comes out 0.1 low, else none. With 2.85 there would be less play, but then {share(T[round(STEP - .1, 3), -.1]['jam'])} of 100 hands jam and no shim is left to take out. A loose hand works, a jammed one does not. So 2.95 stays.

**Play at the fingertip.** While the springs press: {span(sp['usual_lo'], sp['usual_hi'])}. When something pulls the finger outward harder than its spring: {span(pct(F['tip_rule'], .135), pct(F['tip_rule'], 99.865))} with the right shims, in the middle {f2(np.median(F['tip_rule']))}. The gearbox of the motor gives {MOTOR[0] * math.pi / 10800 * 12:.2f} to {MOTOR[1] * math.pi / 10800 * 12:.2f} of it (14 to 18 arc minutes). {F['tip_over']:.0f} of 100 hands are then above our goal of {PLAY_MUST:.2f}.

**Opening.** At 140 the real opening usually differs by {span(op['usual_lo'], op['usual_hi'])} from the angle of the motor. The errors of the two racks and of the gearbox make most of it. How exact the gearbox and its encoder are is our estimate. A gear that swings moves both fingers the same way, so it moves the middle a little, not the opening.

**After some weeks.** A warm body and damp plastic move the racks away from the gear, not toward it. The play of one mesh grows by {span(max(0, dr['usual_lo']), dr['usual_hi'])}. So a hand that runs free on the bench keeps running free.

**Left and right.** Before you set it, the two closed fingers can stand up to {f2(dif['usual_hi'])} different from the body. One wrong tooth gives 3.14. So a difference above 1.6 means a wrong tooth, a smaller one is set with the motor plate.

![Run-out of the gear](results/rail_drive_runout.png)

**Springs.** One jaw is pulled with {c['usual_lo']:.0f} to {c['usual_hi']:.0f} N closed and {o['usual_lo']:.0f} to {o['usual_hi']:.0f} N at 140. Without power {grip['usual_lo']:.0f} to {grip['usual_hi']:.0f} N stay on the pads after friction. Right and left differ by {d0['usual_hi']:.1f} N closed and {d1['usual_hi']:.1f} N open at most, when the pieces come from the same length. The thick spring is stretched by {e44['worst_lo']:.0f} and the thin one by {e17['worst_lo']:.1f} or more when the hand is closed, so they never go loose. At the open stop they get {k44['usual_hi']:.0f} N (limit of our pull test 40) and {k17['usual_hi']:.1f} N (limit 22).

**Air round the thick spring.** Above the gear {span(gs['usual_lo'], gs['usual_hi'])}. If the rails are not pushed toward the fingertips it is only {span(gs0['usual_lo'], gs0['usual_hi'])}, so do not skip that in step 2. Below the deck {span(gd['usual_lo'], gd['usual_hi'])}, but only with a deck that is bent straight. As it comes from the shop, it can touch the spring in {share(gd0['outside_percent'])} of 100 hands.

## All stacks

"Usual" holds 99.7 of 100 hands. "Outside" is the share of hands outside the need. Worst case means every size at its worst limit at once. The first stack is outside its need mostly because the teeth are loose. That is what the shims are for.

| Stack | State | Needed | Drawn | Worst case | Usual | Outside, of 100 | Verdict | Biggest causes |
|---|---|---|---|---|---|---|---|---|
{chr(10).join(rows)}

Every single size with its source: [results/rail_drive_sizes.csv](results/rail_drive_sizes.csv).

## What we do not know

- How high the two rail seats come out in PET-CF. Print one shell and measure from the parting line down to the seat: 30.20.
- How thick the teeth of the JLCMC gear and racks are. We use the figures of another maker (KHK). Measure each rack over a 1.70 pin: 12.18 as drawn.
- How true the recess in the motor runs. CubeMars gives only a general class, that allows 0.2.
- How flat the shop delivers the deck and the motor plate.
"""
    with open(os.path.join(HERE, 'rail_drive.md'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


def main():
    F = {}
    os.makedirs(OUT, exist_ok=True)
    drive(F), room(), middle(F), opening(), turning(F), axial(F), springs(F)
    write_csv(os.path.join(OUT, 'rail_drive.csv'), ALL)
    write_csv(os.path.join(OUT, 'rail_drive_sizes.csv'), SIZES)
    w = F['way', B]
    panels(os.path.join(OUT, 'rail_drive_shims.png'), 'Free way of one jaw while the other one is held, springs out', f'Blue: {READ[0]:.2f} to {READ[1]:.2f}, good. Red: change shims. Below 0 the teeth jam. Calculated, not measured',
           [('no shims', w[0]), ('one shim on each screw', w[1]), ('two shims on each screw', w[2])], READ, 'Free way at the tightest place, mm. Higher bar = more hands', 1.0)
    r = lambda n, s: PICK[n, s].result.values
    panels(os.path.join(OUT, 'rail_drive_runout.png'), 'How far the gear swings over one turn', f'Pointer on the teeth. Blue: up to {TIR_NEW:.2f}, good. Calculated with the run-out the motor drawing allows',
           [('hub just screwed on', r('Gear runs out over one turn, pointer reading, hub not moved to the middle', B)), ('hub pushed to the middle', r('Gear runs out over one turn, hub pushed to the middle as far as its play lets it', B)),
            ('best of three places, then pushed', r('Gear runs out over one turn, best of the three places of the hub, then pushed', C))], (-1, TIR_NEW), 'Reading of the pointer, mm. Higher bar = more hands', .35)
    page(F)
    return F


if __name__ == '__main__':
    F = main()
    for q in ALL:
        print(f"{q['state'][:8]:8s} {q['stack'][:88]:88s} {q['need'][:18]:18s} n {q['nominal']:7.3f} w {q['worst_lo']:7.3f} {q['worst_hi']:7.3f} u {q['usual_lo']:7.3f} {q['usual_hi']:7.3f} m {q['mean']:6.3f} out {q['outside_percent']:5.2f}")
    for k, v in list(F['shims'].items()) + list(F['try'].items()):
        print(k, {a: ([round(i, 1) for i in b] if a == 'share' else round(b, 2)) for a, b in v.items() if a not in ('play', 'least')}, np.percentile(v['play'], [.135, 5, 50, 95, 99.865]).round(3))
    print({k: v for k, v in F.items() if isinstance(v, float) or k == 'tir'}, np.percentile(F['tip_rule'], [.135, 5, 50, 95, 99.865]).round(3))
