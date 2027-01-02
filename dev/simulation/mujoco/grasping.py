"""Chooses where to grip a part and where to put it.

The planner knows the exact pose and shape of every part. There is no camera and no vision in this simulation.
A grip is only accepted if the arm can reach it and the real gripper outline (fingers, links, body, electronics
box, camera) stays clear of the bin walls, the floor and the other parts, on the way in and while closing."""
import math

import mujoco
import numpy as np
from scipy.ndimage import maximum_filter

import arm_model
import common
import motion
import three_fingers
from common import MM, RAD, rot

DOWN = np.array([0, 0, -1.0])
unit = lambda v: v / np.linalg.norm(v)


def frame(u, a):
    """tool rotation with x = closing direction u and z = approach direction a"""
    return np.column_stack([u, np.cross(a, u), a])


def lowest(q, R, v=DOWN, neck=True):
    """how far the part reaches from its centre in direction v (m). neck=False: only the body of a bottle"""
    if q['shape'] == 'box':
        return float(np.abs(v @ R) @ q['half'])
    c = float(v @ R[:, 2])
    s = math.sqrt(max(0.0, 1 - c * c))
    e = max(q['z0'] * c, q['z1'] * c) + q['r'] * s
    if q['shape'] == 'bottle' and neck:
        e = max(e, q['top'] * c + q['neck_r'] * s)
    return e


class World:
    """a second copy of the scene that is only used for thinking"""
    HIGH = .030                                                            # m above the rim that a place spot must be reachable at

    def __init__(self, m, info):
        self.m, self.d, self.info, self.hand = m, mujoco.MjData(m), info, info['hand']
        self.tip_z = self.hand.tip_z
        self.Binv = np.linalg.inv(info['base'])
        name = [m.geom(i).name for i in range(m.ngeom)]
        pick = lambda *k: np.array([i for i, n in enumerate(name) if n.startswith(k)], int)
        self.grip = pick(*self.hand.ALL)
        self.pads = pick(*self.hand.PADS)
        self.wide = pick(*[k for k in self.hand.ALL if k in ('knuckle_', 'link_', 'flink_', 'body_')])
        self.finger = set(map(int, pick(*self.hand.LOW)))
        self.side = [np.array([i for i in self.grip if name[i].endswith('_' + e)]) for e in self.hand.KEYS]
        self.arm = np.array([i for i in pick('arm_') if not name[i].startswith('arm_mount') and m.geom_bodyid[i] != m.body('arm_mount').id])
        self.bins = pick('source_', 'target_')
        self.fixed = np.array([m.geom(n).id for n in ('bed', 'robot_plate', 'cable_deck', 'board', 'mast', 'boom', 'cell_camera', 'laptop')])
        self.env = np.r_[self.bins, self.fixed]
        self.round = {m.geom(g).id: q['r'] for q, gs in zip(info['parts'], info['geoms']) if q['shape'] != 'box' for g in gs}
        self.part = [np.array([m.geom(g).id for g in gs]) for gs in info['geoms']]
        self.owner, self.touched = {int(g): k for k, gs in enumerate(self.part) for g in gs}, {}
        self.adr = [m.jnt_qposadr[m.joint(q['name']).id] for q in info['parts']]
        self.j = {n: m.jnt_qposadr[m.joint(n).id] for n in self.hand.joints(0.0)}
        c = self.box = info['box']['source']
        self.floor = info['bins']['source'][2] + c['floor'] * MM               # both bins have the same floor
        self.rims = {k: info['bins'][k][2] + b['height'] * MM for k, b in info['box'].items()}
        self.rim = max(self.rims.values())                                     # height to travel over
        self.lean = math.tan(c.get('draft_deg', 0) * RAD)                  # bin walls lean out by this much per height
        self.foot = np.array(c['outer']) / 2 * MM - c['height'] * MM * self.lean      # half size of the bin floor
        self.tip_gap, self.min_face = c.get('tip_gap_mm', 2.5) * MM, c.get('min_face_mm', 8) * MM      # fingertips over the floor, smallest face between the pads
        self.pad_end = c.get('pad_end_mm', 2) * MM                          # this much of the pad at the tip does not count
        self.whole_push = True                                               # False: as in the published runs of the first design, seeds 280 to 319
        self.ft, self.hit, self.touch, self.seen, self.bad = np.zeros(6), -1, 0.0, None, set()

    # ---- put things somewhere ----
    def sync(self, d):
        """take over the part poses"""
        self.d.qpos[:] = d.qpos

    def pose(self, i):
        a = self.adr[i]
        R = np.empty(9)
        mujoco.mju_quat2Mat(R, self.d.qpos[a + 3:a + 7])
        return R.reshape(3, 3), self.d.qpos[a:a + 3].copy()

    def put_part(self, i, R, p):
        from common import quat
        a = self.adr[i]
        self.d.qpos[a:a + 3], self.d.qpos[a + 3:a + 7] = p, quat(R)

    def open(self, w):
        for n, v in self.hand.joints(w).items():
            self.d.qpos[self.j[n]] = v

    def reach(self, R, p, near):
        """move the arm so the flange is at (R, p). Returns the joint angles or None"""
        T = np.eye(4)
        T[:3, :3], T[:3, 3] = R, p
        q = arm_model.ik_near(self.Binv @ T, near)
        if q is not None:
            self.d.qpos[:6] = q
        return q

    def update(self):
        mujoco.mj_kinematics(self.m, self.d)
        mujoco.mj_comPos(self.m, self.d)

    def near(self, A, B, far):
        """pairs that may be closer than `far` and a lower limit of their distance: ball against ball, then the ball of one against
        the bounding box of the other. Only saves time, the exact distance decides"""
        x, rb, box, M = self.d.geom_xpos, self.m.geom_rbound, self.m.geom_aabb, self.d.geom_xmat
        xa, xb, ra, rrb = x[A], x[B], rb[A], rb[B]
        v = xa[:, None] - xb[None]
        D = np.sqrt((v * v).sum(2)) - ra[:, None] - rrb[None]
        i, j = np.nonzero(D < far)
        if len(i):
            v, a, b = v[i, j][:, None], A[i], B[j]
            q = np.maximum(np.abs((v @ M[b].reshape(-1, 3, 3))[:, 0] - box[b, :3]) - box[b, 3:], 0)
            p = np.maximum(np.abs((-v @ M[a].reshape(-1, 3, 3))[:, 0] - box[a, :3]) - box[a, 3:], 0)
            low = np.maximum(D[i, j], np.maximum(np.sqrt((q * q).sum(1)) - ra[i], np.sqrt((p * p).sum(1)) - rrb[j]) - 1e-6)
            k = low < far
            return i[k].tolist(), j[k].tolist(), low[k].tolist()
        return (), (), ()

    def gap(self, A, B, stop, far=.03, brush=0.0):
        """smallest distance (m) between two sets of geoms, at most `far`. Stops early below `stop`.
        brush: a finger may push a lying round part aside by up to this share of its radius. See self.touched"""
        best = far
        for i, j, low in zip(*self.near(A, B, far)):
            if low < best:
                d = mujoco.mj_geomDistance(self.m, self.d, int(A[i]), int(B[j]), far, self.ft)
                if d < stop and brush and -brush * self.round.get(int(B[j]), 0) < d and abs(d) > 1e-6:
                    v, z = self.ft[3:] - self.ft[:3], self.d.geom_xmat[B[j]].reshape(3, 3)[:, 2]
                    v = v / np.linalg.norm(v)
                    if abs(v[2]) < .8 and abs(z[2]) < .5 and abs(v @ z) < .5:
                        k, n = self.owner[int(B[j])], v[:2] * np.sign(d)           # n: way the part has to give, away from the finger
                        if stop - d > self.touched.get(k, (0, 0))[0]:
                            self.touched[k] = (stop - d, n / np.linalg.norm(n))
                        self.touch = max(self.touch, stop - d)
                        continue
                best = min(best, d)
                if best < stop:
                    self.hit = int(A[i])
                    break
        return best

    def inside(self, x):
        """True if point x is inside the outline of the source bin (above it counts as inside)"""
        c, w = self.info['bins']['source'], self.box['wall'] * MM
        far = max(0, self.rims['source'] - x[2]) * self.lean                          # the bin gets smaller towards the floor
        a, b = np.array(self.box['outer']) / 2 * MM - w - far
        u, v = abs(x[0] - c[0]), abs(x[1] - c[1])
        return u < a and v < b and (u + v) * math.sqrt(.5) < (sum(self.box['outer']) / 2 - self.box['corner_cut']) * MM * math.sqrt(.5) - w - far

    def others(self, i):
        o = [g for k, g in enumerate(self.part) if k != i]
        return np.r_[self.env, np.concatenate(o)] if o else self.env

    # ---- grips ----
    def grips(self, i, near):
        """possible grips of part i: closing direction u, approach a, width w, contact point, all in the world"""
        if self.hand.COUNT == 3:
            return self.grips3(i)
        q = self.info['parts'][i]
        R, p = self.pose(i)
        q['axis'] = R[:, 2]
        out, PAD_H, PAD_W, W_MAX = [], self.hand.PAD_H, self.hand.PAD_W, self.hand.W_MAX

        def add(u, w, aligned, spots, extra=0.0):
            """spots: points where the part can touch a pad, from its centre: a face, or a line on round parts"""
            a0 = unit(DOWN - (DOWN @ u) * u)
            As = [a0]
            for v in aligned:
                v = v if v[2] < 0 else -v
                if 1e-3 < 1 - v @ a0 and -v[2] > math.cos(28 * RAD):
                    As.insert(0, v)
            face = np.linalg.matrix_rank(spots, tol=1e-6) == 2
            for a in As:
                t = np.cross(a, u)
                T, A = spots @ t, spots @ a
                e_floor = (p[2] - self.floor - self.tip_gap - .012 * math.sqrt(max(0, 1 - a[2] ** 2))) / -a[2] - self.hand.dip(w)      # the tips of OLGA Link go down a little while closing
                want = {round(min(e, e_floor), 4) for e in (.020, min(A.max() + .002, .034), .011, .005, -.002, A.min() + .012)}
                for e in sorted(want):
                    up = (A < e - self.pad_end) & (A > e - PAD_H)
                    for o in [0.0] + [s * k for k in (.007, .014, .021, .028, .035, .042) for s in (1, -1)]:
                        on = up & (np.abs(T - o) < PAD_W / 2 - (0 if face else min(.003, self.min_face)))      # contact points under the pad
                        if np.count_nonzero(on) < 3:
                            continue
                        over, wide = np.ptp(A[on]), np.ptp(T[on])
                        if (min(over, wide) if face else max(over, wide)) < self.min_face:
                            continue
                        c = p + t * o
                        tilt = math.degrees(math.acos(min(1, -a[2])))
                        off = math.hypot(T[on].mean(), max(0, A[on].mean() + .01))             # pull beside the middle of the part
                        cost = extra + .05 * tilt + off / MM * (.04 + .35 * q['mass']) + .04 * max(0, 24 - over / MM) + .03 * max(0, 16 - wide / MM) + .02 * abs(e - .02) / MM
                        out.append(dict(part=i, u=u, a=a, w=w, c=c, e=e, cost=cost, off=o, over=over))

        g9, line = np.linspace(-1, 1, 9), lambda c: np.linspace(q['z0'], q['z1'], 33)[:, None] * c
        if q['shape'] == 'box':
            for k in range(3):
                u, w = R[:, k], 2 * q['half'][k]
                if abs(u[2]) < math.sin(25 * RAD) and w < W_MAX:
                    j, l = [n for n in range(3) if n != k]
                    grid = (g9[:, None, None] * R[:, j] * q['half'][j] + g9[None, :, None] * R[:, l] * q['half'][l]).reshape(-1, 3)
                    add(u, w, [R[:, j], R[:, l]], grid)
        else:
            c, w = R[:, 2], 2 * q['r']
            if abs(c[2]) < .77:                                           # lying: across the axis
                u = unit(np.cross([0, 0, 1.0], c))
                add(u, w, [np.cross(c, u)], line(c))
            else:                                                         # standing: any direction
                for y in np.arange(0, 180, 22.5) * RAD:
                    u = np.array([math.cos(y), math.sin(y), 0])
                    add(unit(u - (u @ c) * c), w, [c], line(c))
            if q['shape'] != 'bottle' and abs(c[2]) < math.sin(25 * RAD) and 2 * q['z1'] < W_MAX:      # flat ends
                f = np.arange(0, 2 * math.pi, .4)
                ring = np.concatenate([(np.cos(f)[:, None] * R[:, 0] + np.sin(f)[:, None] * R[:, 1]) * q['r'] * k for k in (.35, .7, 1)])
                if q['shape'] == 'tube':
                    ring = ring[-len(f):]                                 # only the rim of a tube is there
                add(c, 2 * q['z1'], [], ring, .3)
        return out

    def grips3(self, i):
        """grips of part i with three round fingers, u = direction from the middle of the hand to the first finger, c = point on the axis of the hand, w = opening.
        A round part that stands sits in the middle of the three. Boxes, and round parts that lie, are rectangles when the hand looks at them: three_fingers.py
        finds the turns where all three fingers touch at the same moment. A part that leans too much for that goes with two parallel faces between one finger and the two others"""
        q, H = self.info['parts'][i], self.hand
        R, p = self.pose(i)
        q['axis'] = c = R[:, 2]
        out, two, r = [], 2 * H.r, q.get('r', 0)

        def add(u, a, w, c, S, extra=0.0):
            """c: point on the axis of the hand, seen from the middle of the part. S: for every finger the heights (from, to) at which it can touch the part, counted along a from there"""
            far, t = w / 2 + H.r, np.cross(a, u)
            lowest_ = min((c + far * (math.cos(k) * u + math.sin(k) * t))[2] for k in (0, three_fingers.THIRD, -three_fingers.THIRD))      # the finger that is lowest when the hand is tilted
            s = math.sqrt(max(0, 1 - a[2] ** 2))
            e_floor = (p[2] + lowest_ - self.floor - self.tip_gap - H.r * s) / -a[2]
            lo, hi = max(s[0] for s in S), min(s[1] for s in S)
            flat = hi - lo > 1e-6                                            # a line or a face, not the single point of a lying round part
            want = {round(min(e, e_floor), 4) for e in (.020, min(hi + .002, .034), .011, .005, lo + .012)}
            for e in sorted(want):
                a0, a1 = max(lo, e - H.PAD_H), min(hi, e - self.pad_end)
                if (a1 - a0 < self.min_face) if flat else not a0 <= lo <= a1:
                    continue
                over, mid = (a1 - a0, (a0 + a1) / 2) if flat else (.024, lo)
                o = math.sqrt(max(0, c @ c - (c @ a) ** 2))                  # the middle of the part beside the axis of the hand
                off = math.hypot(o, max(0, mid + .01))
                cost = extra + .05 * math.degrees(math.acos(min(1, -a[2]))) + off / MM * (.04 + .35 * q['mass']) + .04 * max(0, 24 - over / MM) + .02 * abs(e - .02) / MM
                out.append(dict(part=i, u=u, a=a, w=w, c=p + c, e=e, cost=cost, off=o, over=over))

        def around(a, e1, h, mid, heights, free=None):
            """a rectangle seen along a. e1: direction of its first side, h: half sizes, mid: its middle seen from the middle of the part,
            heights(Q): where a finger that touches at Q = (along e1, along e2) finds the part. free: direction of an end that must not be touched"""
            e2 = np.cross(a, e1)
            for g in three_fingers.grips(*(round(2 * x / MM, 1) for x in h), H.r / MM):
                w = g['w'] * MM
                if not H.o[0] + .0005 < w < H.W_MAX or g['mu'] * 1.5 > q['mu_plan'] or free is not None and (g['n'] @ [e1 @ free, e2 @ free]).max() > .3:
                    continue
                S = [heights(*Q * MM) for Q in g['Q']]
                if all(S):
                    add(math.cos(g['th']) * e1 + math.sin(g['th']) * e2, a, w, mid + (e1 * g['x'][0] + e2 * g['x'][1]) * MM, S, 3 * g['mu'] / q['mu_plan'])

        def between(u, D, half, line):
            """one finger on side u of a part of width D, two on the other side. half: half length of the part, line(x, a, t): heights of the part at x along it"""
            far = (D + two) / 1.5                                            # middle of the hand to the middle of a finger
            w, y = 2 * (far - H.r), far * math.sqrt(.75)
            if w > H.W_MAX or w < H.o[0] + .0005 or y + .004 > half:
                return
            a = unit(DOWN - (DOWN @ u) * u)
            for s in (1, -1):
                t = np.cross(a, s * u)
                for o in (0.0, .007, -.007, .014, -.014, .021, -.021):
                    if y + .004 + abs(o) <= half:
                        S = [line(o + x, a, t) for x in (0.0, y, -y)]
                        if all(S):
                            add(s * u, a, w, t * o - s * u * far / 4, S)

        near = math.cos(28 * RAD)                                            # the hand may lean this far
        if q['shape'] == 'box':
            k = int(np.argmax(np.abs(R[2])))
            if abs(R[2, k]) > near:                                          # one side looks up
                j, l = [n for n in range(3) if n != k]
                z = q['half'][k] - min(.003, q['half'][k] / 3)
                around(-R[:, k] * np.sign(R[2, k]), R[:, j], (q['half'][j], q['half'][l]), np.zeros(3), lambda x, y: (-z, z))
                return out
            for k in range(3):
                u, D = R[:, k], 2 * q['half'][k]
                if abs(u[2]) < math.sin(25 * RAD):
                    j, l = [n for n in range(3) if n != k]

                    def line(x, a, t, j=j, l=l):
                        """where the upright line at x along t crosses the face, 3 mm away from its edges"""
                        lo, hi = -1.0, 1.0
                        for n in (j, l):
                            m, b, h = a @ R[:, n], x * (t @ R[:, n]), q['half'][n] - min(.003, q['half'][n] / 3)
                            if abs(m) < 1e-6:
                                if abs(b) > h:
                                    return None
                                continue
                            s = sorted(((-h - b) / m, (h - b) / m))
                            lo, hi = max(lo, s[0]), min(hi, s[1])
                        return (lo, hi) if hi > lo else None
                    a = unit(DOWN - (DOWN @ u) * u)
                    t = np.cross(a, u)
                    between(u, D, abs(t @ R[:, j]) * q['half'][j] + abs(t @ R[:, l]) * q['half'][l], line)
        elif abs(c[2]) < math.sin(28 * RAD):                                 # lying round part, seen from the side. Of a bottle only the body, and not the end with the neck
            a = unit(DOWN - (DOWN @ c) * c)
            L = (q['z1'] - q['z0']) / 2

            def heights(x, y):
                s = math.sqrt(max(0, r * r - y * y)) if abs(x) > L - 1e-5 and abs(y) < r - 1e-5 else 0.0      # the flat end is a disc, the long side is touched in one point
                return -s, s
            around(a, c, (L, r), c * (q['z0'] + q['z1']) / 2, heights, free=c if q['shape'] == 'bottle' else None)
        elif abs(c[2]) < .77:                                                # leaning: across the axis
            u = unit(np.cross([0, 0, 1.0], c))

            def line(x, a, t):
                s = x / (t @ c) if abs(t @ c) > .3 else 9.0
                return ((s * (a @ c),) * 2) if q['z0'] + .002 < s < q['z1'] - .002 else None
            a = unit(DOWN - (DOWN @ u) * u)
            between(u, 2 * r, (q['z1'] - q['z0']) / 2 * abs(np.cross(a, u) @ c) + abs(q['z0'] + q['z1']) / 2, line)
        elif H.o[0] < 2 * r < H.W_MAX:                                       # standing: any direction
            v = c if c[2] < 0 else -c
            for a in [v] + ([DOWN] if 1e-3 < 1 - v @ DOWN else []):
                S = [tuple(sorted((q['z0'] * (c @ a), q['z1'] * (c @ a))))] * 3
                x0 = unit(np.cross([0, 1.0, 0], a))
                for n in range(8):
                    y = n * math.pi / 12
                    add(x0 * math.cos(y) + np.cross(a, x0) * math.sin(y), a, 2 * r, np.zeros(3), S)
        return out

    def with_room(self, cand, deep=.0025):
        """three fingers: leaves out the grips where a finger would stand in a wall, or deeper than this in another part. The fingers stand in the same places
        for all three ways round, so this looks at every grip at once. It only saves time, check() decides"""
        if not cand:
            return cand
        H, r = self.hand, self.hand.r
        u, a, c, e, w = (np.array([g[k] for g in cand]) for k in ('u', 'a', 'c', 'e', 'w'))
        w = np.minimum(w + .006, H.MAX)                                      # the smallest opening that check() tries
        t, turn = np.cross(a, u), np.interp(w, H.o, H.turn) - np.interp(w - .006, H.o, H.turn)
        k = turn[:, None] + np.arange(3) * three_fingers.THIRD
        D = np.cos(k)[..., None] * u[:, None] + np.sin(k)[..., None] * t[:, None]
        up = np.array([.0, .008, .016, .026, .036]) + r * .5                 # points on the middle line of each finger, from just above the tip
        X = (c[:, None] + D * (w / 2 + r)[:, None, None])[:, :, None] + (e[:, None] - up)[:, None, :, None] * a[:, None, None]
        ok = np.ones(len(cand), bool)
        b, half = self.info['bins']['source'], np.array(self.box['outer']) / 2 * MM - self.box['wall'] * MM
        low = np.maximum(0, self.rims['source'] - X[..., 2])
        for i in (0, 1):                                                     # straight walls of the bin
            ok &= ((half[i] - low * self.lean - np.abs(X[..., i] - b[i]) > r - deep) | (low <= 0)).all((1, 2))
        part = np.array([g['part'] for g in cand])
        for j, q in enumerate(self.info['parts']):
            R, p = self.pose(j)
            Y = (X - p) @ R
            if q['shape'] == 'box':
                v, give = np.abs(Y) - q['half'], deep
                d = np.sqrt((np.maximum(v, 0) ** 2).sum(-1)) + np.minimum(v.max(-1), 0)
            else:
                v = np.stack([np.hypot(Y[..., 0], Y[..., 1]) - q['r'], np.abs(Y[..., 2] - (q['z0'] + q['z1']) / 2) - (q['z1'] - q['z0']) / 2], -1)
                d, give = np.sqrt((np.maximum(v, 0) ** 2).sum(-1)) + np.minimum(v.max(-1), 0), deep + (.5 * q['r'] if abs(R[2, 2]) < .5 else 0)      # a lying round part may be pushed aside
            ok &= (d > r - give).all((1, 2)) | (part == j)
        return [g for g, o in zip(cand, ok) if o]

    def ways(self, g):
        """the tool rotations that give the same grip: two fingers the other way round, three fingers a third of a turn further"""
        if self.hand.COUNT == 2:
            return [frame(g['u'], g['a']), frame(-g['u'], g['a'])]
        R = frame(g['u'], g['a']) @ self.hand.grip_frame(g['w']).T
        return [R @ rot('z', k * 2 * math.pi / 3) for k in (0, 1, -1)]

    def flange(self, g, lift=0.0):
        """flange pose for a grip: the tips sit e below the contact point"""
        return g['R'], g['c'] + g['a'] * (g['e'] - self.tip_z(g['w']) - lift)

    def come_in(self, g, lift=0.0):
        """the same, moved sideways so both fingers have room. Closing then pulls the part to the middle"""
        R, p = self.flange(g, lift)
        s = g.get('shift', 0.0)
        return R, p + (R[:, 0] * s if np.ndim(s) == 0 else R[:, :2] @ s)

    def check(self, g, q_near, room=.0015):
        """clearance (m) of a grip over the approach and the closing move, None if it does not work.
        room: smallest gap (m) allowed between the gripper and the other parts"""
        i = g['part']
        others, q_i = self.others(i), self.info['parts'][i]
        lying = q_i['shape'] != 'box' and abs(q_i['axis'][2]) < .5 and (self.hand.COUNT == 3 or abs(q_i['axis'] @ g['u']) < .5)
        # clearance per finger, push neighbours aside, roll the part itself off a wall (shares of the radius)
        ways = ((.008, 0, 0), (.005, 0, 0), (.003, 0, 0), (.005, .3, 0), (.003, .3, 0)) if room > .001 else ((.003, 0, 0), (.002, 0, 0), (.003, .5, 0)) + (((.007, .3, .4),) if lying else ())
        deep = max(c - .0012 + r * q_i.get('r', 0) for c, _, r in ways) + ways[0][0]
        for clear, brush, roll in ways:
            wo = min(g['w'] + 2 * clear, self.hand.MAX)
            most = clear - .0012 + roll * q_i.get('r', 0)
            ok, low, self.touch = True, .010, 0.0
            self.touched.clear()
            q = q_near
            g['shift'] = 0.0
            for lift in (0.0, .010, .025, .050):
                q = self.reach(*self.come_in(g, lift), q)
                if q is None:
                    return None
                if lift == 0:
                    self.open(wo)
                    self.update()
                    if self.whole_push and clear == ways[0][0] and self.gap(self.wide, self.env, -deep, .001) < -deep:
                        return None                                        # so far in a wall that no smaller opening and no shift can help. Saves time only
                    room_ = [self.gap(k, others, -.02, .010) for k in self.side]
                    if min(room_) < .0015:
                        if self.hand.COUNT == 2:
                            g['shift'] = float(np.clip((room_[0] - room_[1]) / 2, -most, most))
                        else:
                            s = np.array(room_) @ self.hand.dirs(wo) * 2 / self.hand.COUNT
                            g['shift'] = s * min(1.0, most / max(np.hypot(*s), 1e-9))
                        q = self.reach(*self.come_in(g), q)
                        if q is None:
                            return None
                    g['q'] = q
                self.open(wo)
                self.update()
                low = min(low, self.gap(self.grip, others, room, .010, brush))
                if low < room or self.gap(self.grip, self.part[i], .0012, .004, roll) < .0012:
                    ok = False
                    break
            if ok:
                self.reach(*self.come_in(g), q)
                for w in (g['w'] + clear, g['w']):
                    self.open(w)
                    self.update()
                    closed = w == g['w']                                   # the pads now touch the part, so only check them against the bins
                    if self.gap(np.setdiff1d(self.grip, self.pads) if closed else self.grip, others, .0005, .004, brush) < .0005 or \
                            closed and self.gap(self.pads, self.env, .0005, .004) < .0005:
                        ok = False
                        break
                w = g['w'] + .016                                          # nothing but the part may be between the pads
                x, m = g['c'], g['u']
                if self.hand.COUNT == 2:
                    for k in (-1, 1):
                        y = x + k * m * w / 2
                        ok = ok and self.inside(y)
                else:
                    ok = ok and all(self.inside(x + g['R'][:, :2] @ v * w / 2) for v in self.hand.dirs(w))
            if ok:                                                         # a closer look at the way in
                for lift in (.005, .018, .032, .041):
                    q = self.reach(*self.come_in(g, lift), g['q'])
                    self.open(wo)
                    self.update()
                    if q is None or self.gap(self.grip, others, room, .004, brush) < room or self.gap(self.grip, self.part[i], .0012, .004, roll) < .0012:
                        ok = False
                        break
            if ok and self.touched:
                ok = self.can_give(i)
            if ok:
                g['brush'] = bool(self.touched)
                g['open'], g['gap'] = wo, min(low, room - self.touch) if self.touch else low
                return g['gap']
            if low < -.006:                                                # far inside something, a smaller opening will not help
                return None
        return None

    def can_give(self, i, step=.0012):
        """True if every part a finger would push aside is light and has somewhere to go. Parts behind it may be
        pushed along too, as long as the chain does not end at a wall, at a heavy part or at the part to be gripped"""
        keep, ok, seen = self.d.qpos.copy(), True, {i}
        moves = sorted(((k, n * deep) for k, (deep, n) in self.touched.items()), key=lambda m: m[0] != i)
        while moves and ok:
            k, v = moves.pop(0)
            own = k == i and len(seen) == 1 and i in self.touched              # the part to be gripped is rolled towards the middle
            if not own and (k in seen or self.info['parts'][k]['mass'] > .3 or len(seen) > 4):
                ok = False
                break
            seen.add(k)
            R, p = self.pose(k)
            self.put_part(k, R, p + np.array([*v, 0]) + [0, 0, .0004])
            self.update()
            ok = self.gap(self.part[k], self.bins, -step, .004) >= -step
            for j, G in enumerate(self.part):
                if ok and j != k:
                    d = self.gap(self.part[k], G, -.02, .002)
                    if d < -step:
                        if own:
                            ok = False
                        moves.append((j, unit(v) * -d))
        self.d.qpos[:] = keep
        return ok

    def on_top(self, i):
        """True if another part lies on part i: lifting i by 5 mm would run into it"""
        R, p = self.pose(i)
        self.put_part(i, R, p + [0, 0, .005])
        self.update()
        o = [g for k, g in enumerate(self.part) if k != i]
        hit = self.gap(self.part[i], np.concatenate(o), -.0025, .002) < -.0025 if o else False
        self.put_part(i, R, p)
        return hit

    def plan_pick(self, todo, near, avoid=(), want=5, room=.0015, covered=False):
        """best grip over all parts in `todo`. avoid: (part, u, contact) of grips that failed before.
        covered: also take parts with another part on them. That one would come along or fall down on the way"""
        cand = []
        for i in todo:
            if self.on_top(i) != covered:
                continue
            R, p = self.pose(i)
            q = self.info['parts'][i]
            top = p[2] + lowest(q, R, -DOWN) - self.floor
            base = -.035 * top / MM
            for g in self.grips(i, near):
                if any(i == k and abs(g['u'] @ u) > .97 and np.linalg.norm(g['c'] - c) < .012 for k, u, c in avoid):
                    continue
                g['cost'] += base
                cand.append(g)
        if self.hand.COUNT == 3:
            cand = self.with_room(cand)
        cand.sort(key=lambda g: g['cost'])
        good, now = [], np.concatenate([np.r_[self.pose(i)[1], self.pose(i)[0].ravel() * .02] for i in range(len(self.part))])
        if self.seen is None or np.abs(now - self.seen).max() > 1e-4:         # parts have moved: forget what was tried
            self.seen, self.bad = now, set()
        for g in cand:
            key = (g['part'], room, *np.round(np.r_[g['u'], g['a'], g['c'] / 20 * 1000, g['e'] / 20 * 1000], 2))
            if key in self.bad:
                continue
            best = None
            ways = self.ways(g)
            for s in range(len(ways)):                                     # all ways round, take the shorter turn of joint 6
                R = ways[s]
                g['R'] = R
                q = self.reach(*self.flange(g), near)
                self.hit = -1
                if q is not None:
                    turn = abs(q[5] - near[5]) + 2 * max(0, abs(q[5]) - math.pi)
                    if best is None or turn < best[0]:
                        best = (turn, R, s)
            if best is None:
                continue
            for s in range(len(ways)):
                h = dict(g, R=ways[(best[2] + s) % len(ways)])
                if self.check(h, near, room) is not None:
                    h['cost'] += .12 * max(0, 6 - h['gap'] / MM) + .15 * abs(h['q'][5] - near[5])
                    good.append(h)
                    break
                if self.hit in self.finger:                                # turning round does not help the fingers
                    self.bad.add(key)
                    break
            else:
                if self.whole_push:                                        # both ways round failed: do not try again before a part has moved
                    self.bad.add(key)
            if len(good) >= want:
                break
        return sorted(good, key=lambda g: g['cost'])

    # ---- placing ----
    def height_map(self, bin_, skip, step=.005):
        """top surface of a bin with its parts, by casting rays from above. Part `skip` is left out"""
        c = self.info['bins'][bin_]
        a, b = np.array(self.info['box'][bin_]['outer']) / 2 * MM
        X, Y = np.arange(-a, a + 1e-6, step), np.arange(-b, b + 1e-6, step)
        if skip is not None:
            R, p = self.pose(skip)
            self.put_part(skip, R, [0, 0, -1])
        grp = np.array([0, 0, 0, 1, 0, 0], np.uint8)
        self.d.qpos[:6] = PARK                                             # arm out of the way
        self.update()
        H = np.full((len(X), len(Y)), self.floor)
        gid = np.zeros(1, np.int32)
        for i, x in enumerate(X):
            for k, y in enumerate(Y):
                s = mujoco.mj_ray(self.m, self.d, [c[0] + x, c[1] + y, 1.05], DOWN, grp, 1, -1, gid)
                H[i, k] = 1.05 - s if s >= 0 else self.floor
        if skip is not None:
            self.put_part(skip, R, p)
        return X + c[0], Y + c[1], H

    def level(self, i, g, held=None):
        """held pose of the part in the tool, and the tool tilt about its closing axis that sets the part down flat"""
        R, p = self.pose(i)
        Rf, pf = self.flange(g)
        Rh, ph = held or (Rf.T @ R, Rf.T @ (p - pf))
        q, full = self.info['parts'][i], Rh
        if self.hand.COUNT == 2:
            Rg = np.eye(3)                                                 # x is the closing direction, the part may hang turned about it
        else:                                                              # three fingers: x is the side of the part that is level in the hand
            e = Rh[:, int(np.argmin(np.abs(Rh[2])))] if q['shape'] == 'box' else np.array([-Rh[1, 2], Rh[0, 2], 0])
            Rg = rot('z', math.atan2(e[1], e[0])).T
        Rh = Rg @ Rh                                                       # seen from the grip
        if q['shape'] == 'box':
            v = Rh[:, int(np.argmin(np.abs(Rh[0])))]
        else:
            v = Rh[:, 2]
            if abs(v[0]) > .7:
                return full, ph, 0.0, Rg
        b = math.atan2(v[2], v[1])
        b = (b + math.pi / 4) % (math.pi / 2) - math.pi / 4
        return full, ph, (b if abs(b) < 30 * RAD else 0.0), Rg

    def plan_place(self, g, near, bad=(), bin_='target', tries=120, held=None):
        """free, low spot in the bin for the held part, not next to a spot in `bad`. held: how the part sits in the hand,
        if that is known better than from the grip. Returns tool pose, joint angles, opening for release"""
        i = g['part']
        q = self.info['parts'][i]
        keep = self.d.qpos.copy()
        Rh, ph, tilt, Rg = self.level(i, g, held)
        X, Y, H = self.height_map(bin_, i)
        step = X[1] - X[0]
        c = self.info['bins'][bin_]
        spots, edge, rim = [], np.array(self.info['box'][bin_]['outer']) / 2 * MM - .004, self.rims[bin_]
        for yaw in np.arange(-180, 180, 30) * RAD:
            Rt = rot('z', yaw) @ np.diag([1., -1, -1]) @ rot('x', -tilt) @ Rg
            Rp = Rt @ Rh
            ex, ey = (max(lowest(q, Rp, s * v) for s in (1, -1)) for v in (np.array([1., 0, 0]), np.array([0, 1., 0])))
            nx, ny = (2 * int(math.ceil((e + .003) / step)) + 1 for e in (ex, ey))
            Z = maximum_filter(H, size=(nx, ny), mode='constant', cval=9.0)
            low, tall = lowest(q, Rp), lowest(q, Rp, -DOWN)
            # fingers need room along the closing direction, three fingers all round
            fx, fy = (abs(Rt[k, 0]) * (g['w'] / 2 + .02) if self.hand.COUNT == 2 else g['w'] / 2 + .02 for k in (0, 1))
            for a, x in enumerate(X):
                for b, y in enumerate(Y):
                    if Z[a, b] > rim - .001 or any(math.hypot(x - v[0], y - v[1]) < .02 for v in bad):
                        continue
                    z = Z[a, b]
                    wall = max(0, abs(x - c[0]) + fx - edge[0]) + max(0, abs(y - c[1]) + fy - edge[1])
                    cost = (z - self.floor) / MM + wall / MM * .8 + .010 * np.hypot(x - c[0] + .05, y - c[1] - .05) / MM + 1.2 * abs(math.remainder(yaw, math.pi / 2)) + \
                        .05 * max(0, np.hypot(x - .13, y - .13) / MM - 440) + \
                        (.4 * max(0, (z + low + tall - rim) / MM - 8) if y < c[1] + .02 else 0)      # tall parts to the far side
                    spots.append((cost, yaw, x, y, z + low))
        spots.sort(key=lambda s: s[0])
        used, best, n = [], None, 0
        others = self.others(i)
        for cost, yaw, x, y, z in spots:
            if any(abs(yaw - u[0]) < .01 and abs(x - u[1]) < .009 and abs(y - u[2]) < .009 for u in used):
                continue
            used.append((yaw, x, y))
            n += 1
            if n > tries or (best and cost > best['cost'] + 6):
                break
            Rt = rot('z', yaw) @ np.diag([1., -1, -1]) @ rot('x', -tilt) @ Rg
            Rp = Rt @ Rh
            for up in (.0015, .005, .010, .016, .024, .034):
                if best and cost + up / MM * .8 >= best['cost']:
                    break
                P = np.array([x, y, z + up])
                pf = P - Rt @ ph
                over = self.rim + self.tip_z(g['w']) + self.HIGH + max(0.0, low - (Rt @ ph)[2] - self.tip_z(g['w']))
                if self.reach(Rt, np.array([pf[0], pf[1], max(over, pf[2] + .05)]), near) is None:     # also from above
                    break
                qa = self.reach(Rt, pf, near)
                if qa is None:
                    break
                self.put_part(i, Rp, P)
                wo = None
                self.open(g['w'])                                          # coming down, fingers still on the part
                self.update()
                if self.gap(self.grip, others, .0015, .01) < .0015:
                    continue
                for clear in (.007, .004):
                    self.open(min(g['w'] + 2 * clear, self.hand.MAX))
                    self.update()
                    if self.gap(self.part[i], others, .001, .004) < .001:
                        break
                    if self.gap(self.grip, others, .0015, .01) >= .0015:
                        wo = min(g['w'] + 2 * clear, self.hand.MAX)
                        break
                if wo is not None:
                    tot = cost + up / MM * .8 + .4 * abs(qa[5] - near[5])
                    if best is None or tot < best['cost']:
                        best = dict(R=Rt, p=pf, q=qa, open=wo, cost=tot, up=up, Rp=Rp, P=P, part=i)
                    break
        self.d.qpos[:] = keep
        if best:
            best.update(Rh=Rh, ph=ph)
        return best

    # ---- pushing ----
    def depth(self, i, x, v):
        """how far part i reaches against direction v from its centre plane, along the line through point x (m). None if the line misses it"""
        best, o = None, x - .15 * v
        for g in self.part[i]:
            r = mujoco.mju_rayGeom(self.d.geom_xpos[g], self.d.geom_xmat[g], self.m.geom_size[g], o, v, int(self.m.geom_type[g]), None)
            if r >= 0 and (best is None or .15 - r > best):
                best = .15 - r
        return best

    def plan_push(self, todo, near, used, reach=.055):
        """nothing can be gripped: push one part with closed fingers, starting from a free spot behind it.
        A push along a wall is best, the cut corners of the bin then turn the part away from the wall. A push on
        the end of a long part turns it out of a corner. used: (part, direction) that must not be tried again"""
        c = self.info['bins']['source']
        room, all_ = self.foot - .016, np.r_[self.env, np.concatenate(self.part)]
        a, b = self.foot
        out = []
        self.reach(frame(np.array([1.0, 0, 0]), DOWN), np.array([c[0], c[1], self.rim + self.tip_z(0) + .1]), near)
        for i in todo:
            R, p = self.pose(i)
            q = self.info['parts'][i]
            mates = [g for k, g in enumerate(self.part) if k != i]
            for n in range(16):
                f = n * math.pi / 8
                if any(i == u[0] and abs(math.remainder(f - u[1], 2 * math.pi)) < .5 for u in used):
                    continue
                v = np.array([math.cos(f), math.sin(f), 0])
                w = np.array([-v[1], v[0], 0])
                end = lowest(q, R, w)                                      # half length of the part across the push
                near_wall = min(a - abs(p[0] - c[0]), b - abs(p[1] - c[1])) / MM
                along = abs(v[1]) if a - abs(p[0] - c[0]) < b - abs(p[1] - c[1]) else abs(v[0])
                inward = float((c - p)[:2] @ v[:2]) / MM
                for slip in (0, .008, -.008) + ((end - .007, .007 - end) if end > .022 else ()):
                    turn = abs(slip) > .010
                    if turn:                                               # the part turns about its other end
                        pivot, ang = p - w * math.copysign(end, slip), math.copysign(.012 / (2 * end), slip)
                        self.put_part(i, rot('z', ang) @ R, pivot + rot('z', ang) @ (p - pivot) + [0, 0, .001])
                    else:
                        self.put_part(i, R, p + v * .012 + [0, 0, .001])
                    self.update()                                          # can the part move that way at all?
                    wall_hit = self.gap(self.part[i], self.bins, -.02, .002)
                    mate_hit = self.gap(self.part[i], np.concatenate(mates), -.02, .002) if mates else .002
                    self.put_part(i, R, p)
                    self.update()
                    if wall_hit < -.0085:
                        continue
                    half = self.depth(i, p + w * slip, v)
                    if half is None:
                        continue
                    for side, off0 in self.hand.PUSH:                      # fingers one behind the other, or side by side. Three fingers: one ahead, or two
                        for more in (0, .010, .022):
                            off = off0 + more
                            s = p - v * (half + off) + w * slip
                            e = np.r_[c[:2] + np.clip((p + w * slip + v * (reach - half - off0))[:2] - c[:2], -room, room), 0]
                            run = float((e - s)[:2] @ v[:2])
                            if run - more < .025 or np.any(np.abs((s - c)[:2]) > self.foot - .008):
                                continue
                            gain = (run - more) / MM * .4 + (18 * along if near_wall < 26 else 0) + .15 * inward - 25 * q['mass'] - 2 * side \
                                + 1.5 * min(0, wall_hit) / MM + .8 * min(0, mate_hit) / MM - more / MM * .3 - min(abs(slip) / MM * .3, 6)
                            for z in sorted({max(self.floor + .005, p[2] - k * lowest(q, R)) for k in (.5, .1, -.3)}):
                                out.append((gain - (z - self.floor) / MM * .05, i, f, s, v, run, z, side))
        out.sort(key=lambda o: -o[0])
        for _, i, f, s, v, run, z, side in out:
            w = np.array([-v[1], v[0], 0])
            for R in ([frame(u, DOWN) for u in ((v, -v) if side == 0 else (w, -w))] if self.hand.COUNT == 2 else self.ways(dict(u=v if side == 0 else -v, a=DOWN, w=0.0))):
                p0 = np.array([s[0], s[1], z + self.tip_z(0)])
                if self.reach(R, p0, near) is None:
                    continue
                self.open(0)
                self.update()
                if self.gap(self.grip, all_, .0008, .004) >= .0008:
                    if self.whole_push:                                    # the wide parts of the hand must stay clear of the walls until the end
                        free = True
                        for t in (.34, .67, 1.0):
                            free = free and self.reach(R, p0 + v * run * t, near) is not None
                            self.update()
                            free = free and self.gap(self.grip, self.env, .0015, .004) >= .0015
                        if not free:
                            continue
                    Pp, Rs, S = motion.sample([motion.Way(p0, R), motion.Way(p0 + v * run, R)])
                    return dict(part=i, f=f, R=R, p=p0, P=Pp, Rs=Rs, run=run)
                if self.hit in self.finger:
                    break
        return None

    # ---- way from pose to pose ----
    def route(self, q0, T0, T1, back0, back1, z, w, held=None, slow_end=.022, lim=None, now=None):
        """collision checked move: back out along the tool, travel at flange height z, go in along the tool.
        w = opening on the way. now = opening at the start: the fingers still move on the way, so it must be clear with both"""
        (R0, p0), (R1, p1) = T0, T1
        up0, up1 = p0 - R0[:, 2] * back0, p1 - R1[:, 2] * back1
        ways = [motion.Way(p0, R0, slow_after=.010 if back0 else 0)]
        if back0:
            ways.append(motion.Way(up0, R0, .02))
        z0 = max(z, up0[2] + .001)
        ways.append(motion.Way([up0[0], up0[1], z0], R0, .035))
        ways.append(motion.Way([up1[0], up1[1], z], R1, .035))
        if back1:
            ways.append(motion.Way(up1, R1, .02))
        ways.append(motion.Way(p1, R1, slow=slow_end))
        ways = [ways[0]] + [b for a, b in zip(ways[:-1], ways[1:]) if np.linalg.norm(b.p - a.p) > 1e-4 or not np.allclose(a.R, b.R)]
        P, Rs, S = motion.sample(ways)
        Q = motion.follow(P, Rs, q0, self.Binv)
        if Q is None:
            return None
        n0, n1 = back0 + .012, back1 + .012
        i = held[0] if held else None
        others = self.others(i) if held else np.r_[self.env, np.concatenate(self.part)]
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        for o in (w,) if now is None or abs(now - w) < .002 else (w, now):
            self.open(o)
            for k in range(0, len(P), 7):
                mid = n0 < s[k] < s[-1] - n1                               # the ends were checked with the grip itself
                if o != w and not mid:
                    continue
                self.d.qpos[:6] = Q[k]
                if held:
                    self.put_part(i, Rs[k] @ held[1], P[k] + Rs[k] @ held[2])
                self.update()
                if o == w and self.gap(self.arm, others, .006, .02) < .006:
                    return None
                if mid and self.gap(np.r_[self.grip, self.part[i]] if held else self.grip, others, .004, .01) < .004:
                    return None
        return motion.timing(Q, P, S, lim)


PARK = np.radians([90.0, -20.0, 80.0, 20.0, -90.0, 0.0])                  # arm turned away, both bins free from above
