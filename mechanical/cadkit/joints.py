"""Finds the joints of a gripper from its table alone. Pure Python, works inside Fusion too.

groups(o) of the table gives the frame of every moving group at any opening. For every pair of groups this looks for a fixed
line that both share over the whole travel (a turning joint) or a fixed direction (a sliding joint). From these it builds a tree
that starts at the fixed group, finds the joints that close loops, and the gear ratios that tie the rest together.

In a table (then the Fusion build needs no joint list by hand):
    from joints import fusion
    JOINTS, LINKS, DRIVE = fusion(groups, OPENINGS)
In a program:
    m = Mechanism(table)          m.tree, m.loops, m.gears, m.moves (free movements left, 1 is right)
    m.tree[0].value(70.0)         joint value at opening 70, mm or degrees, 0 at the first opening
On the command line:
    python joints.py rail         prints the list and the check at 41 openings, exit code 1 when a group does not fit

Rules: a value is positive along +axis, or right-handed about +axis. The axis points along +x, +y or +z where it can.
Two groups that never move against each other get a 'fixed' joint (in the Fusion list: a slide with the limits 0, 0).
A group whose frame gets longer or shorter (a spring that is drawn by stretching it) cannot be a rigid body. It is listed in m.stretched
and gets a 'fixed' joint, at its length of the first opening, to the group that holds its origin. The check leaves it out.
"""
import bisect
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frames import apply, cross, inverse, mul                          # noqa: E402

TOL_MM, TOL_DEG, N = 0.01, 0.01, 41


class JointError(RuntimeError):
    pass


# ---- small vector helpers
def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def add(a, b, k=1.0):
    return (a[0] + k * b[0], a[1] + k * b[1], a[2] + k * b[2])


def norm(a):
    return math.sqrt(dot(a, a))


def unit(a):
    n = norm(a)
    return (a[0] / n, a[1] / n, a[2] / n)


def sides(a):
    """two directions square to a"""
    u = unit(cross(a, (1.0, 0.0, 0.0) if abs(a[0]) < 0.7 else (0.0, 1.0, 0.0)))
    return u, cross(a, u)


def rotvec(f):
    """turn of a frame as a vector in degrees (0 to 180)"""
    _, x, y, z = f
    s = (y[2] - z[1], z[0] - x[2], x[1] - y[0])                        # 2 sin(angle) times the axis
    n, c = norm(s), x[0] + y[1] + z[2] - 1.0
    if n > 1e-9:
        return tuple(q / n * math.degrees(math.atan2(n, c)) for q in s)
    if c > 0:
        return (0.0, 0.0, 0.0)
    d = [math.sqrt(max((q + 1) / 2, 0)) for q in (x[0], y[1], z[2])]   # half a turn
    i = d.index(max(d))
    col = [(x[0] + 1, x[1], x[2]), (y[0], y[1] + 1, y[2]), (z[0], z[1], z[2] + 1)][i]
    return tuple(180.0 * q for q in unit(col))


def turned(axis, deg, p):
    """point p turned about an axis through zero"""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    q, k = cross(axis, p), dot(axis, p) * (1 - c)
    return tuple(p[i] * c + q[i] * s + axis[i] * k for i in range(3))


def turn_frame(axis, deg, point):
    """frame that turns the world about a line"""
    o = add(point, turned(axis, deg, point), -1.0)
    return (o,) + tuple(turned(axis, deg, e) for e in ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)))


def difference(a, b):
    """(mm, degrees) between two frames"""
    return norm(add(a[0], b[0], -1.0)), norm(rotvec(mul(inverse(a), b)))


# ---- one pair of groups
def fit(A, B):
    """movement of B seen from A. A, B: frames at the same openings.
    Returns (kind or None, point, axis, error in mm, error in degrees), point and axis in the frame of A"""
    T0 = inverse(mul(inverse(A[0]), B[0]))
    D = [mul(inverse(a), b, T0) for a, b in zip(A, B)]                 # x -> R x + p, both in the frame of A
    w = [rotvec(d) for d in D]
    wm = max(w, key=norm)
    if norm(wm) < TOL_DEG:
        pm = max((d[0] for d in D), key=norm)
        if norm(pm) < TOL_MM:
            return 'fixed', (0.0, 0.0, 0.0), (0.0, 0.0, 1.0), norm(pm), norm(wm)
        a = unit(pm)
        e = max(norm(add(d[0], a, -dot(d[0], a))) for d in D)
        return ('slide' if e < TOL_MM else None), mul(inverse(A[0]), B[0])[0], a, e, norm(wm)
    a = unit(wm)
    ed = max(norm(cross(q, a)) for q in w)
    u, v = sides(a)
    m, r = [[0.0, 0.0], [0.0, 0.0]], [0.0, 0.0]                        # least squares for the point that stays where it is
    for d in D:
        cu, cv = add(apply(d, u, True), u, -1.0), add(apply(d, v, True), v, -1.0)
        m[0][0] += dot(cu, cu); m[0][1] += dot(cu, cv); m[1][1] += dot(cv, cv)
        r[0] -= dot(cu, d[0]); r[1] -= dot(cv, d[0])
    det = m[0][0] * m[1][1] - m[0][1] ** 2
    if det < 1e-18:
        return None, (0.0, 0.0, 0.0), a, 1e9, ed
    p = add(tuple((r[0] * m[1][1] - r[1] * m[0][1]) / det * q for q in u), v, (r[1] * m[0][0] - r[0] * m[0][1]) / det)
    e = max(norm(add(apply(d, p), p, -1.0)) for d in D)
    return ('turn' if e < TOL_MM and ed < TOL_DEG else None), p, a, e, ed


class Joint:
    """kind 'turn' | 'slide' | 'fixed', child and parent group, point and axis in the world at the first opening, letter x y z or None,
    limits (lowest, highest) in mm or degrees, value(opening), loop = True when it closes a loop"""
    def __init__(self, mech, child, parent, kind, point, axis, loop=False):
        F, self.m = mech.F0[parent], mech
        self.kind, self.child, self.parent, self.loop = kind, child, parent, loop
        a = apply(F, axis, True)
        big = max(a, key=abs)
        if big < 0:
            a = tuple(-q for q in a)
        self.letter = next((c for c, q in zip('xyz', a) if q > 1 - 1e-7), None)
        if self.letter:
            a = tuple(float(c == self.letter) for c in 'xyz')
        self.axis, p = a, apply(F, point)
        self.point = add(p, a, -dot(p, a)) if kind == 'turn' else mech.F0[child][0]        # turning: the point of the line next to the middle of the flange
        self.point = tuple(0.0 if abs(q) < 1e-9 else q for q in self.point)
        self.name = f'{child} to {parent}' if loop else f'{child} {kind}'
        self.grid = None
        self.grid = self._curve()
        self.limits = (min(self.grid), max(self.grid))

    def _raw(self, o):
        G = self.m.frames(o)
        A, B = G[self.parent], G[self.child]
        A0, B0 = self.m.F0[self.parent], self.m.F0[self.child]
        d = mul(A0, inverse(A), B, inverse(B0))                        # movement of the child in the world of the first opening
        if self.kind == 'slide':
            return dot(d[0], self.axis)
        return dot(rotvec(d), self.axis) if self.kind == 'turn' else 0.0

    def _curve(self):
        out = []
        for o in self.m.fine:
            v = self._raw(o)
            if self.kind == 'turn' and out:
                v += 360.0 * round((out[-1] - v) / 360.0)
                if abs(v - out[-1]) > 150:
                    raise JointError(f'{self.name}: turns more than 150 degrees between two of {len(self.m.fine)} openings, cannot count the turns')
            out.append(v)
        return out

    def value(self, o):
        """joint value at any opening between the first and the last one"""
        v = self._raw(o)
        if self.kind == 'turn':
            x = self.m.fine
            i = min(max(bisect.bisect_right(x, o) - 1, 0), len(x) - 2)
            g = self.grid[i] + (self.grid[i + 1] - self.grid[i]) * (o - x[i]) / (x[i + 1] - x[i])
            v += 360.0 * round((g - v) / 360.0)
        return v

    def move(self, v):
        """frame that moves the child for joint value v, in the world of the first opening"""
        if self.kind == 'turn':
            return turn_frame(self.axis, v, self.point)
        return (tuple(q * v for q in self.axis) if self.kind == 'slide' else (0.0, 0.0, 0.0),) + ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))

    def __repr__(self):
        a = self.letter or '(%.4f, %.4f, %.4f)' % self.axis
        u = {'turn': 'deg', 'slide': 'mm', 'fixed': ''}[self.kind]
        return f'{self.kind:5s} {self.name:22s} {self.child:12s} on {self.parent:12s} at ({self.point[0]:8.3f}, {self.point[1]:8.3f}, {self.point[2]:8.3f}) axis {a}  {self.limits[0]:9.3f} to {self.limits[1]:9.3f} {u}'


class Rank:
    """counts independent equations between the speeds of the groups"""
    def __init__(self, n):
        self.rows, self.n = [], n

    def reduce(self, r):
        r = list(r)
        for k, q in self.rows:
            if r[k]:
                f = r[k]
                r = [a - f * b for a, b in zip(r, q)]
        return r

    def gain(self, rows, keep=True):
        old, g = list(self.rows), 0
        for r in rows:
            r = self.reduce(r)
            k = max(range(self.n), key=lambda i: abs(r[i]))
            if abs(r[k]) > 1e-6:
                self.rows.append((k, [a / r[k] for a in r]))
                g += 1
        if not keep:
            self.rows = old
        return g


class Mechanism:
    def __init__(self, table=None, groups=None, openings=None, strict=True):
        """table: a loaded table.py, or give groups and openings. strict: stop when a group does not fit"""
        self.groups = table.groups if groups is None else groups
        ops = list(table.OPENINGS if openings is None else openings)
        if len(ops) < 2 or ops[0] >= ops[-1]:
            raise JointError(f'OPENINGS is {ops}: it must start with the smallest opening and end with the largest one, for example (0, 70, 140)')
        lo, hi = float(ops[0]), float(ops[-1])
        self.lo, self.hi, self._mem = lo, hi, {}
        self.coarse = [lo + (hi - lo) * i / (N - 1) for i in range(N)]
        self.fine = [lo + (hi - lo) * i / (10 * (N - 1)) for i in range(10 * (N - 1) + 1)]
        self.F0 = self.frames(lo)
        self.names = list(self.F0)
        self.fixed = self.names[0]
        self._check_frames()
        self.F0 = self.frames(lo)
        self.problems = []
        self._fits = {}
        self._build()
        if self.problems and strict:
            raise JointError('\n'.join(self.problems))
        if all(j.kind == 'fixed' for j in self.tree):
            raise JointError('nothing moves: groups(o) gives the same frames at every opening')
        self.moves = self._couple()

    def frames(self, o):
        if o not in self._mem:
            self._mem[o] = self.groups(o)
        return self._mem[o]

    def _check_frames(self):
        size = lambda f: tuple(norm(q) for q in f[1:])
        self.stretched = [g for g in self.names[1:] if any(max(abs(a - b) for a, b in zip(size(self.frames(o)[g]), size(self.F0[g]))) > 1e-6 for o in self.coarse)]
        if self.stretched:                                             # from here on their frames are rigid ones
            old = self.groups
            self.groups = lambda o: {g: (f[0], unit(f[1]), unit(f[2]), unit(f[3])) if g in self.stretched else f for g, f in old(o).items()}
            self._mem.clear()
        for o in self.coarse:
            G = self.frames(o)
            if list(G) != self.names:
                raise JointError(f'groups({o:g}) gives other groups than groups({self.lo:g}): {sorted(set(G) ^ set(self.names))}')
            for g, (_, x, y, z) in G.items():
                bad = max(abs(norm(x) - 1), abs(norm(y) - 1), abs(norm(z) - 1), abs(dot(x, y)), abs(dot(y, z)), abs(dot(x, z)))
                if bad > 1e-6 or norm(add(cross(x, y), z, -1.0)) > 1e-5:
                    raise JointError(f'group {g} at opening {o:g}: its axes are not square, not of length 1 or mirrored (x cross y must be z). Turn it, do not mirror it')

    def pair(self, a, b):
        """fit of b seen from a, remembered"""
        if (a, b) not in self._fits:
            self._fits[a, b] = fit([self.frames(o)[a] for o in self.coarse], [self.frames(o)[b] for o in self.coarse])
        return self._fits[a, b]

    # ---- tree and loops
    def _build(self):
        first, left, self.tree = self.fixed, self.names[1:], []
        inside = [first]

        def hang(g, p):
            k, pt, ax, _, _ = self.pair(p, g)
            self.tree.append(Joint(self, g, p, k, pt, ax))
            left.remove(g)
        stuck = {}                                                     # groups that move as one with an earlier group
        for g in self.stretched:
            still = lambda q: all(norm(add(mul(inverse(self.frames(o)[q]), self.frames(o)[g])[0], mul(inverse(self.F0[q]), self.F0[g])[0], -1.0)) < TOL_MM for o in self.coarse)
            stuck[g] = next((q for q in self.names if q not in self.stretched and still(q)), first)
        for i, g in enumerate(self.names[1:], 1):
            if g in stuck:
                continue
            p = next((q for q in self.names[:i] if q not in stuck and self.pair(q, g)[0] == 'fixed'), None)
            if p:
                stuck[g] = p
        go = [g for g in left if g not in stuck]
        while go:
            new = []
            for g in go:
                p = next((q for q in inside if self.pair(q, g)[0] == 'turn' or (q == first and self.pair(q, g)[0] == 'slide')), None)
                if p:
                    hang(g, p)
                    new.append(g)
            if not new:                                                # a slide on a moving group is the last choice
                for g in go:
                    p = next((q for q in inside if self.pair(q, g)[0] == 'slide'), None)
                    if p:
                        hang(g, p)
                        new.append(g)
                        break
            if not new:
                break
            inside += new
            go = [g for g in go if g not in new]
        for g in go:
            near = sorted((self.pair(q, g)[3] / TOL_MM + self.pair(q, g)[4] / TOL_DEG * (norm(self.pair(q, g)[2]) > 0), q) for q in self.names if q != g)[:2]
            text = ', '.join(f'{q} (off by {self.pair(q, g)[3]:.3f} mm, {self.pair(q, g)[4]:.3f} deg)' for _, q in near)
            self.problems.append(f'group {g} has no joint: no fixed point and no fixed direction with any group that is already held. Nearest: {text}. '
                                 'Check its frame in groups(o): pins must keep their distance at every opening')
        for g, p in stuck.items():
            if p in inside:
                hang(g, p)
        # loops. Every joint that is found moves right, but some are only a result of the others (two jaws that slide apart): the count of equations sorts them out
        self.rank = Rank(6 * (len(self.names)))
        self.rank.gain([[float(i == k) for i in range(self.rank.n)] for k in range(6)])        # the fixed group stands still
        self.mid = self.lo + 0.37 * (self.hi - self.lo)
        for j in self.tree:
            self.rank.gain(self._equations(j))
        self.loops = []
        have = {frozenset((j.child, j.parent)) for j in self.tree}
        spin = {g: self.pair(first, g)[0] != 'slide' and max(norm(rotvec(mul(inverse(self.F0[g]), self.frames(o)[g]))) for o in self.coarse) > TOL_DEG for g in self.names}
        for want in ('turn', 'slide'):
            for i, a in enumerate(self.names):
                for b in self.names[i + 1:]:
                    if a in stuck or b in stuck or a in go or b in go or frozenset((a, b)) in have or self.pair(a, b)[0] != want:
                        continue
                    if want == 'slide' and a != first and not (spin[a] and spin[b]):
                        continue
                    k, pt, ax, _, _ = self.pair(a, b)
                    j = Joint(self, b, a, k, pt, ax, loop=True)
                    if self.rank.gain(self._equations(j), keep=False) >= 2:
                        self.rank.gain(self._equations(j))
                        self.loops.append(j)
        self.joints = self.tree + self.loops

    def _twist(self, g, s, w, p):
        """equation part: speed of group g along s at point p plus its turning about w"""
        r = [0.0] * self.rank.n
        i = 6 * self.names.index(g)
        m = cross(p, s)
        for k in range(3):
            r[i + k], r[i + 3 + k] = s[k], m[k] + w[k]
        return r

    def _now(self, j):
        """point (in 100 mm) and axis of a joint half way"""
        f = mul(self.frames(self.mid)[j.parent], inverse(self.F0[j.parent]))
        return tuple(q / 100.0 for q in apply(f, j.point)), apply(f, j.axis, True)

    def _equations(self, j):
        p, a = self._now(j)
        (u, v), O, E = sides(a), (0.0, 0.0, 0.0), ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
        rows = [(e, O) for e in E] if j.kind != 'slide' else [(u, O), (v, O)]
        rows += [(O, e) for e in E] if j.kind != 'turn' else [(O, u), (O, v)]
        return [[c - d for c, d in zip(self._twist(j.child, s, w, p), self._twist(j.parent, s, w, p))] for s, w in rows]

    def speed(self, j):
        """row that gives the speed of a joint, slides in 100 mm, turns in rad"""
        p, a = self._now(j)
        s, w = (a, (0.0, 0.0, 0.0)) if j.kind == 'slide' else ((0.0, 0.0, 0.0), a)
        return [c - d for c, d in zip(self._twist(j.child, s, w, p), self._twist(j.parent, s, w, p))]

    # ---- gears and other couplings that no joint shows
    def ratio(self, a, b):
        """k when value b = k x value a over the whole travel, else None"""
        i = max(range(len(a.grid)), key=lambda q: abs(a.grid[q]))
        if abs(a.grid[i]) < 1e-9:
            return None
        k = sum(x * y for x, y in zip(a.grid, b.grid)) / sum(x * x for x in a.grid)
        return k if max(abs(y - k * x) for x, y in zip(a.grid, b.grid)) < 0.01 else None

    def _couple(self):
        """finds the gears (or belts) that are needed on top of the joints; returns the number of free movements that is left"""
        self.gears = []
        T = [j for j in self.tree if j.kind != 'fixed']
        free = lambda: self.rank.n - len(self.rank.rows)
        first = self.motor() if T else None                            # gears start at the motor
        key = lambda j: (j is not first, j.parent != self.fixed, T.index(j))
        for b in sorted(T, key=key):
            for a in sorted(T, key=key):
                if free() <= 1:
                    return free()
                if a is b:
                    break
                k = self.ratio(a, b)
                if k is None or abs(k) < 1e-9:
                    continue
                un = lambda j: 0.01 if j.kind == 'slide' else math.radians(1.0)
                ra, rb = self.speed(a), self.speed(b)
                f = k * un(b) / un(a)
                if self.rank.gain([[y - f * x for x, y in zip(ra, rb)]]):
                    self.gears.append((a, b, k))
                    break
        return free()

    # ---- check
    def solve(self, o):
        """frames of all groups at opening o, from the joints alone"""
        M = {self.fixed: ((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))}
        for j in self.tree:
            M[j.child] = mul(M[j.parent], j.move(j.value(o)))
        return {g: mul(self.frames(o)[self.fixed], inverse(self.F0[self.fixed]), m, self.F0[g]) for g, m in M.items()}

    def check(self, n=N):
        """largest difference between joints and table at n openings: {name: (mm, degrees)}"""
        out = {}
        for i in range(n):
            o = self.lo + (self.hi - self.lo) * i / (n - 1)
            S, G = self.solve(o), self.frames(o)
            for g in S:
                if g in self.stretched:
                    continue
                e = difference(S[g], G[g])
                w = out.get(g, (0.0, 0.0))
                out[g] = (max(w[0], e[0]), max(w[1], e[1]))
            for j in self.loops:
                A = mul(S[j.parent], inverse(self.F0[j.parent]))
                B = mul(S[j.child], inverse(self.F0[j.child]))
                d = mul(inverse(A), B)
                q = d if j.kind == 'turn' else mul(inverse(j.move(j.value(o))), d)
                e = (norm(add(apply(q, j.point), j.point, -1.0)), norm(cross(rotvec(q), j.axis)) if j.kind == 'turn' else norm(rotvec(q)))
                w = out.get(j.name, (0.0, 0.0))
                out[j.name] = (max(w[0], e[0]), max(w[1], e[1]))
        bad = {k: v for k, v in out.items() if v[0] > TOL_MM or v[1] > TOL_DEG}
        if bad:
            raise JointError('joints and table do not agree: ' + ', '.join(f'{k} {v[0]:.4f} mm {v[1]:.4f} deg' for k, v in bad.items()))
        return out

    def motor(self, name=None):
        """the joint the motor turns: group `name`, else group 'pinion', else the turning joint on the fixed group that turns most"""
        T = {j.child: j for j in self.tree}
        if name or 'pinion' in T:
            if (name or 'pinion') not in T:
                raise JointError(f'motor group {name} does not exist or does not move, there are {list(T)}')
            return T[name or 'pinion']
        c = [j for j in self.tree if j.parent == self.fixed and j.kind == 'turn'] or [j for j in self.tree if j.parent == self.fixed and j.kind == 'slide']
        return max(c, key=lambda j: j.limits[1] - j.limits[0])

    # ---- for Fusion
    def fusion(self, margin=0.5):
        """(JOINTS, LINKS, DRIVE) as asm_fusion.py reads them. Limits: only slides on the fixed group, `margin` mm wider than the travel"""
        J = []
        for j in self.joints:
            if not j.letter and j.kind == 'turn':
                raise JointError(f'{j.name}: the axis {j.axis} is not along x, y or z at the first opening, Fusion cannot take it')
            lim = None
            if j.kind == 'fixed':
                lim = (0.0, 0.0)
            elif j.kind == 'slide' and j.parent == self.fixed:
                lim = (round(j.limits[0] - margin, 3), round(j.limits[1] + margin, 3))
            J.append(('turn' if j.kind == 'turn' else 'slide', j.name, j.child, j.parent, tuple(round(q, 6) for q in j.point), 'z' if j.kind == 'fixed' else j.letter or tuple(round(q, 9) for q in j.axis), lim))
        u = lambda j, v: ('%.6f mm' if j.kind == 'slide' else '%.6f deg') % abs(v)
        L = [(f'{a.name} drives {b.name}', a.name, b.name, u(a, max(1, abs(1 / k))), u(b, max(1, abs(k))), k < 0) for a, b, k in self.gears]
        near = lambda j: sum(j.child in (q.child, q.parent) for q in self.joints)
        base = [j for j in self.tree if j.parent == self.fixed and j.kind != 'fixed']
        ring = {g for q in self.loops for g in (q.child, q.parent)}
        d = max(base, key=lambda j: (j.child in ring and j.kind == 'turn', near(j), -base.index(j)))       # an arm of a loop: Fusion follows it best
        return J, L, (d.name, d.value)

    def free(self):
        """joints on the fixed group that no loop and no fixed ratio ties to the others, for example a cam: Fusion has to be told their value"""
        tied = {g for j in self.loops for g in (j.child, j.parent)} | {q.child for a, b, _ in self.gears for q in (a, b)}
        return [j for j in self.tree if j.parent == self.fixed and j.kind != 'fixed' and j.child not in tied]

    def text(self):
        out = [f'fixed group {self.fixed}, {len(self.names) - 1} moving groups, opening {self.lo:g} to {self.hi:g}']
        out += [str(j) for j in self.tree] + ['closes a loop:'] * bool(self.loops) + [str(j) for j in self.loops]
        out += [f'gear  {b.name} = {k:.6f} x {a.name}' for a, b, k in self.gears]
        out += [f'stretched group {g}: stays at its first length' for g in self.stretched]
        out.append(f'free movements left: {self.moves}' + ('' if self.moves == 1 else '. It should be 1: one movement of the table is not tied to the others by a joint or a fixed ratio'))
        return '\n'.join(out)


def fusion(groups, openings):
    """JOINTS, LINKS, DRIVE for a table.py"""
    m = Mechanism(groups=groups, openings=openings)
    m.check()
    return m.fusion()


def main(a):
    from asm import Asm
    try:
        try:
            m = Mechanism(Asm(a[0]).T)
        except ModuleNotFoundError as e:
            if e.name != 'table':
                raise
            sys.exit(f'no table.py for "{a[0]}" in the folder mechanical')
        print(m.text())
        e = m.check()
    except JointError as q:
        print('NOT GOOD:', q)
        return 1
    print(f'check at {N} openings: worst {max(v[0] for v in e.values()):.6f} mm, {max(v[1] for v in e.values()):.6f} deg')
    if 'fusion' in a[1:]:
        J, L, D = m.fusion()
        print('JOINTS = [' + ',\n          '.join(map(repr, J)) + ']\nLINKS = [' + ',\n         '.join(map(repr, L)) + f']\nDRIVE = {D[0]!r}')
    return 0


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1:]))
