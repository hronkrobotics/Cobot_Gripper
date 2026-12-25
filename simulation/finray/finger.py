"""Parametric soft finger and the current finger, as beam frames and as outlines.

Finger frame, mm: x = distance behind the pad plane, z = height above the seat, y = width.
Rib angle: 0 is square to the front wall, plus means the back end sits nearer the tip.
"""
import json
import math
import os
import numpy as np
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
from beamfe import Builder, line_nodes, Pair, Rounded

WIDTH = 27.0
Z0 = 13.0              # top of the soft foot, both walls are held here
KEY_CLEAR = 44.0       # the bent 4 mm hex key needs free space up to this height
KEY_X = (4.0, 19.0)    # x range the bent key sweeps
RHO = 1.01e-3          # g/mm3, PEBA 90A
WIDE = 1.20            # a 27 mm wide wall is stiffer than a narrow strip. The 3D check (verify.py width) gives 1.14 to 1.15 for
                       # the chosen finger, so this is 4 to 5 % too stiff and that check fails. doe_soft.py material has a
                       # case with 1.15 that shows how little it changes

# start point of the study
BASE = dict(tf=1.68, tb=2.52, tr=1.26, n=3, ang=0.0, wb=25.0, wt=8.0, L=90.0, hs=55.0, hook=0.0, scoop=0.0,
            zk=KEY_CLEAR, zc=KEY_CLEAR, ht=4.0, z0=Z0, z1=KEY_CLEAR, rf=1.0)


class Soft:
    """Front wall, back wall and n ribs, closed by a solid tip.
    tf, tb, tr  thickness of front wall, back wall, ribs
    wb, wt, L   depth at the base, depth at the tip, tip height above the seat
    zk          the back wall is upright to here, then runs straight to the tip
    hs          height of the hard shell behind the back wall
    scoop       the front face is flat at x = 0 up to zc, then a hollow arc of this depth, then flat at x = 0
                again over the height ht of the solid tip
    hook        other front shape: the face stands back by this much up to zc, then curves forward to the tip
    z1          the first rib stays above this height, n = 0 gives a hollow arch"""
    kind = 'soft'

    def __init__(self, **kw):
        p = dict(BASE)
        p.update(kw)
        self.p = p
        self.width = WIDTH
        for k, v in p.items():
            setattr(self, k, v)
        self.n = int(round(self.n))
        self.back = [(self.wb, self.z0), (self.wb, self.zk), (self.wt, self.L)]
        self.tilt = math.atan2(self.wb - self.wt, self.L - self.zk)       # lean of the upper back wall
        # arc of the front face: radius, centre (x, z). zc is the height where it starts
        self.ze = self.L - self.ht                              # height where the arc ends
        c = self.ze - self.zc
        if self.scoop > 0:
            self.R = (c * c / 4 + self.scoop ** 2) / (2 * self.scoop)
            self.arc = (self.scoop - self.R, self.zc + c / 2)
        elif self.hook > 0:
            self.R = (c * c + self.hook ** 2) / (2 * self.hook)
            self.arc = (self.hook - self.R, self.zc)
        else:
            self.R = None
        self.lip = self.hook                                   # x of the flat part of the front face
        # back wall centre line: upright, then parallel to the sloping face
        c = math.cos(self.tilt)
        xb = self.wb - self.tb / 2
        zk = self.zk + (self.wb - self.tb / 2 / c - xb) / math.tan(self.tilt)
        self.bc = np.array([(xb, self.z0), (xb, zk), (self.wt - self.tb / 2 / c, self.L)])
        self._ribs()

    # ---- geometry -------------------------------------------------------
    def front_x(self, z, off=None):
        """x of the front wall at height z, off = distance behind the front face (default: centre line)"""
        off = self.tf / 2 if off is None else off
        z = np.asarray(z, float)
        if self.R is None:
            return np.zeros_like(z) + off
        d = np.minimum(np.abs(z - self.arc[1]), self.R)
        x = self.arc[0] + np.sqrt((self.R + off) ** 2 - d ** 2)
        return np.where(z < self.zc, self.lip + off, np.where(z > self.ze, off, x))

    def front_normal(self, z):
        """unit normal of the front face, pointing at the object"""
        z = np.asarray(z, float)
        if self.R is None:
            return np.tile([-1.0, 0.0], (len(z), 1))
        s = np.where((z < self.zc) | (z > self.ze), 0.0, (z - self.arc[1]) / (self.R + self.tf / 2))
        return np.column_stack([-np.sqrt(1 - s ** 2), -s])

    def back_x(self, z):
        return np.interp(z, self.bc[:, 1], self.bc[:, 0])

    def back_tilt(self, z):
        return np.where(np.asarray(z) > self.bc[1, 1], self.tilt, 0.0)

    def _ribs(self):
        ta = math.tan(math.radians(self.ang))
        low = min(KEY_X[0] * ta, KEY_X[1] * ta)                      # lowest point over the key space
        first = self.z1 + self.tr / 2 / math.cos(math.radians(self.ang)) - low
        top = self.L - self.ht
        self.pitch = (top - first) / max(self.n, 1)
        self.ribs = []
        for i in range(self.n):
            zf = first + i * self.pitch                                # height of the rib line at x = 0
            ends = []
            for wall in (self.front_x, self.back_x):
                lo, hi = -2.0, self.wb + 5
                for _ in range(60):
                    m = 0.5 * (lo + hi)
                    lo, hi = (m, hi) if float(wall(min(max(zf + m * ta, self.z0), self.L))) > m else (lo, m)
                ends.append((lo, zf + lo * ta))
            self.ribs.append(tuple(ends))
        self.valid = self.wt >= self.tf + self.tb + 0.8 and self.hs < self.L - 12
        if self.n:
            self.valid &= self.pitch - self.tr >= 3.5 and self.ribs[-1][1][1] + self.tr / 2 < self.L - self.ht - 1.0

    def polygon(self, z_low=None, fillet=None):
        """section of the finger above z_low with its fillets"""
        z_low = self.z0 if z_low is None else z_low
        rf = self.rf if fillet is None else fillet
        zz = np.r_[z_low - 5, max(self.zc, z_low) - 1e-6, np.linspace(max(self.zc, z_low), self.ze, 60), self.ze + 1e-6, self.L] \
            if self.R else np.array([z_low - 5, self.L])
        face = list(zip(self.front_x(zz, 0.0), zz))
        outer = Polygon(face + [(self.wt, self.L)] + self.back[::-1][1:2] + [(self.wb, z_low - 5)])
        inner = outer.buffer(-1e-9)
        front = Polygon(face + list(zip(self.front_x(zz, self.tf), zz))[::-1])
        up = (self.wt - math.sin(self.tilt) * 6, self.L + math.cos(self.tilt) * 6)
        backw = LineString([(self.wb, z_low - 6), (self.wb, self.zk), up]).buffer(self.tb, cap_style=2, join_style=2, single_sided=True)
        parts = [front, backw, box(-1, self.L - self.ht, self.wb, self.L + 1)]
        parts += [LineString([a, b]).buffer(self.tr / 2, cap_style=2) for a, b in self.ribs]
        s = unary_union(parts).intersection(inner)
        if rf > 0:
            s = s.buffer(rf, 16).buffer(-rf, 16).intersection(inner)          # round the inside corners
        s = biggest(s.intersection(box(-1, z_low, 100, self.L + 1)))
        return biggest(round_top(s, outer, min(2.0, self.ht / 2), self.L - 6))

    # ---- beam model -------------------------------------------------------
    def frame(self, h=1.0, E=75.0, nu=0.45, eps0=None, free_front=False, wide=WIDE):
        B = Builder()
        zt = self.L - self.ht / 2
        rd = lambda v: round(float(v), 6)
        zs = sorted({self.z0, rd(self.L - self.ht), rd(zt), self.L} | {rd(a[1]) for a, _ in self.ribs} | ({rd(self.zc)} if self.R else set()))
        z = np.r_[np.concatenate([line_nodes((0, u), (0, v), h)[:-1, 1] for u, v in zip(zs[:-1], zs[1:])]), self.L]
        solid = lambda z: np.where(0.5 * (z[1:] + z[:-1]) > self.L - self.ht, 20.0, 1.0)
        self.front_ids = B.path(np.column_stack([self.front_x(z), z]), self.tf, 'front', solid(z))
        zs = sorted({self.z0, rd(zt), rd(self.L - self.ht), rd(self.bc[1, 1])} | {rd(b[1]) for _, b in self.ribs})
        z = np.r_[np.concatenate([line_nodes((0, u), (0, v), h)[:-1, 1] for u, v in zip(zs[:-1], zs[1:])]), rd(zt)]
        self.back_ids = B.path(np.column_stack([self.back_x(z), z]), self.tb, 'back', solid(z))
        B.path([(self.front_x(rd(zt)), rd(zt)), (self.back_x(rd(zt)), rd(zt))], self.ht, 'tip')
        for a, b in self.ribs:
            za, zb = rd(a[1]), rd(b[1])
            rib_path(B, np.array([float(self.front_x(za)), za]), np.array([float(self.back_x(zb)), zb]),
                     self.tr, self.tf, self.tb, self.rf, h, float(self.back_tilt(zb)))
        f = B.frame(self.width, E * wide, nu, eps0)
        f.fix([self.back_ids[0]] if free_front else [self.front_ids[0], self.back_ids[0]])
        return f

    def front_pair(self, f, obj, mu):
        ids = self.front_ids[f.X[self.front_ids, 1] < self.L - 0.9]       # the last mm is a round corner
        z = f.X[ids, 1]
        return Pair(ids, np.full(len(ids), self.tf / 2), self.front_normal(z), trib(z), obj, mu)

    def shell_plates(self, gap=0.1, r=3.0):
        """the hard shell behind the back wall as two flat rounded plates: upright, then along the slope up
        to hs. Returns (shape, test that tells which points it can touch)"""
        out = []
        zk = self.zk
        knee = np.array([self.wb, zk])
        T, H = 12.0, 300.0
        for lean, top in ((0.0, min(self.hs, zk)), (self.tilt, self.hs)):
            if lean > 0 and self.hs <= zk:
                break
            n = np.array([math.cos(lean), math.sin(lean)])
            up = np.array([-n[1], n[0]])
            end = knee + up * ((200.0 if lean == 0 and self.hs > zk else top - zk) / up[1])        # upper end of the plate
            shape = Rounded(end + n * (gap + T / 2) - up * H / 2, r, T / 2 - r, H / 2 - r, lean)
            test = (lambda x, z: z <= zk) if lean == 0 else (lambda x, z: (z > zk) & (z < self.hs + 12))
            out.append((shape, test))
        return out

    def shell_pairs(self, f, gap=0.1, mu=0.2):
        """contact of the back wall with the shell plates"""
        ids, z = self.back_ids, f.X[self.back_ids, 1]
        out = []
        for shape, test in self.shell_plates(gap):
            sel = test(None, z)
            if sel.any():
                m = int(sel.sum())
                n = np.array([math.cos(shape.phi), math.sin(shape.phi)])
                out.append(Pair(ids[sel], np.full(m, self.tb / 2), np.tile(n, (m, 1)), trib(z)[sel], shape, mu))
        return out

    def tip_node(self):
        return self.front_ids[-1]

    def zmid(self):
        return 0.5 * (self.z0 + self.L)


def chosen():
    """the finger we picked, its parameters are stored in finger_geometry.json"""
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'finger_geometry.json')
    with open(f, encoding='utf-8') as g:
        return Soft(**json.load(g)['soft_finger']['parameters'])


def biggest(g):
    """largest polygon of a shapely result, drops slivers"""
    if g.geom_type == 'Polygon':
        return g
    return max((q for q in g.geoms if q.geom_type == 'Polygon'), key=lambda q: q.area)


def round_top(s, solid, r, z):
    """rounds the corners of the filled outline (solid) above height z"""
    cut = solid.difference(solid.buffer(-r, 16).buffer(r, 16)).intersection(box(-50, z, 100, 1000))
    return s.difference(cut.buffer(1e-9)).buffer(0)


def trib(z):
    d = np.diff(z)
    return np.r_[d[0] / 2, (d[:-1] + d[1:]) / 2, d[-1] / 2]


def rib_path(B, a, b, tr, tf, tb, rf, h, lean):
    """rib between two wall centre lines: stiff inside the walls, thicker in the fillets"""
    d = b - a
    Lr = np.hypot(*d)
    e = d / Lr
    s0 = tf / 2 / (abs(e[0]) + 1e-9)
    s1 = Lr - tb / 2 / (abs(e[0] * math.cos(lean) + e[1] * math.sin(lean)) + 1e-9)
    if s1 - s0 < 0.5:
        B.path(np.array([a, b]), max(tr, 2.0), 'rib', 5.0)
        return
    if rf > 0 and s1 - s0 > 2 * rf + 0.5:
        free = line_nodes((s0 + rf, 0), (s1 - rf, 0), h)[1:-1, 0]
        cuts = np.r_[0.0, s0, s0 + rf / 2, s0 + rf, free, s1 - rf, s1 - rf / 2, s1, Lr]
    else:
        rf = 0.0
        cuts = np.r_[0.0, s0, line_nodes((s0, 0), (s1, 0), h)[1:-1, 0], s1, Lr]
    mid = 0.5 * (cuts[1:] + cuts[:-1])
    dist = np.minimum(mid - s0, s1 - mid)
    add = rf - np.sqrt(np.maximum(rf ** 2 - np.clip(rf - dist, 0, rf) ** 2, 0.0))
    t = np.where(dist < 0, tr + 2 * rf, tr + 2 * add)
    B.path(a + e * cuts[:, None], t, 'rib', np.where(dist < 0, 20.0, 1.0))


class Current:
    """The current finger (already printed): a hollow arch without ribs. Sizes measured from the STEP file
    (X, Y there become x = -71.29 - X and z = Y - 161.34 + 5, the shell floor under it is 5 mm)."""
    kind = 'current'
    FLOOR, LEN, width = 5.0, 148.66, 30.0
    FRONT, BACK = (176.51, 239.73, 247.962), (-16.92, 222.55, 94.632)      # arc centre and radius of the outer faces

    def __init__(self):
        o = self.FLOOR - 161.34
        self.o = o
        self.L = self.LEN + self.FLOOR
        self.z0 = 18.0 + self.FLOOR                 # top of the solid foot
        self.hs = 70.0 + self.FLOOR                 # end of the dovetail rail
        self.tf, self.tb = 5.0, 8.0
        self.p, self.valid, self.n = dict(kind='current'), True, 0
        self.cf, self.Rf = np.array([-71.29 - self.FRONT[0], self.FRONT[1] + o]), self.FRONT[2]
        self.cb, self.Rb = np.array([-71.29 - self.BACK[0], self.BACK[1] + o]), self.BACK[2]
        self.z_flat = 230.67 + o

    def front_x(self, z, off=2.5):
        z = np.asarray(z, float)
        return np.where(z < self.z_flat, off, self.cf[0] + np.sqrt(np.maximum((self.Rf + off) ** 2 - (z - self.cf[1]) ** 2, 0)))

    def _arc(self, z, R):
        return self.cb[0] + np.sqrt(np.maximum(R ** 2 - (np.asarray(z, float) - self.cb[1]) ** 2, 0))

    def back_x(self, z):
        # the outer face is flat along the rail, so the wall gets thicker toward the foot
        return np.where(np.asarray(z) < self.cb[1], 0.5 * (40.21 + self._arc(z, self.Rb - 8)), self._arc(z, self.Rb - 4))

    def back_t(self, z):
        return np.where(np.asarray(z) < self.cb[1], 40.21 - self._arc(z, self.Rb - 8), 8.0)

    def polygon(self, z_low=None, fillet=None):
        z = lambda y: y + self.o
        zz, zb = z(np.linspace(230.67, 310.0, 60)), z(np.linspace(300.0, 230.67, 60))
        outer = [(0, z(161.34))] + list(zip(self.front_x(zz, 0.0), zz)) + list(zip(self._arc(zb, self.Rb), zb)) \
            + [(40.21, z(219.56)), (40.21, z(174.38)), (27.17, z(161.34))]
        zi, zj = z(np.linspace(230.70, 289.87, 60)), z(np.linspace(289.87, 179.34, 90))
        hole = [(5.0, z(179.34))] + list(zip(self.front_x(zi, 5.0), zi)) + list(zip(self._arc(zj, self.Rb - 8), zj))[1:]
        s = Polygon(outer, [hole]).buffer(0)
        return biggest(s.intersection(box(-50, self.z0 if z_low is None else z_low, 100, 400)))

    def frame(self, h=1.0, E=75.0, nu=0.45, eps0=None, free_front=False, rail=True, wide=WIDE):
        B = Builder()
        zt = 294.0 + self.o                          # the walls join in a solid tip above here
        z = line_nodes((0, self.z0), (0, zt), h)[:, 1]
        mid = 0.5 * (z[1:] + z[:-1])
        g = np.where(mid > zt - 6, 5.0, 1.0)
        self.front_ids = B.path(np.column_stack([self.front_x(z), z]), self.tf, 'front', g)
        self.back_ids = B.path(np.column_stack([self.back_x(z), z]), self.back_t(mid), 'back', g)
        # solid tip, 13 mm thick falling to a point, its centre line starts between the two walls
        zz = line_nodes((0, zt), (0, self.L), h)[:, 1]
        thick = lambda q: np.interp(q, [zt, self.L - 10, self.L], [13.0, 9.5, 1.5])
        nose = np.column_stack([self.front_x(zz, 0.0) + thick(zz) / 2, zz])
        B.path([(self.front_x(zt), zt), nose[0], (self.back_x(zt), zt)], 10.0, 'tip', 5.0)
        self.nose_ids = B.path(nose, thick(0.5 * (zz[1:] + zz[:-1])), 'tip')
        self.half = np.r_[np.full(len(z) - 1, self.tf / 2), thick(zz) / 2]
        f = B.frame(self.width, E * wide, nu, eps0)
        f.fix([self.front_ids[0], self.back_ids[0]])
        if rail:      # the dovetail rail holds the outer face of the back both ways. The middle of this thick wall can
            top = self.hs - self.tb / 3          # still lean near the end of the rail, a third of the wall fits the solid code
            f.fix(self.back_ids[(z > self.z0) & (z <= top)], (0,))
        return f

    def front_pair(self, f, obj, mu):
        ids = np.r_[self.front_ids[:-1], self.nose_ids]
        X = f.X[ids]
        n = self.cf - X
        n /= np.hypot(n[:, 0], n[:, 1])[:, None]
        n[X[:, 1] < self.z_flat] = (-1.0, 0.0)
        return Pair(ids, self.half, n, trib(X[:, 1]), obj, mu)

    def shell_plates(self, **kw):
        return []

    def shell_pairs(self, f, **kw):
        return []

    def tip_node(self):
        return self.nose_ids[-1]

    def zmid(self):
        return 0.5 * (self.z0 + self.L)


def sideways(f, base_nodes, load_node, rail=()):
    """stiffness (N/mm) against a sideways (y) push at load_node. Out-of-plane part of the frame:
    each member bends across its width, shears and twists. rail = nodes held sideways."""
    X, el = f.X, f.el
    n = len(X)
    d = X[el[:, 1]] - X[el[:, 0]]
    L = np.hypot(d[:, 0], d[:, 1])
    c, s = d[:, 0] / L, d[:, 1] / L
    E, G = f.E, f.E / (2 * (1 + f.nu))
    EI = E * f.t * f.b ** 3 / 12
    lo, hi = np.minimum(f.t, f.b), np.maximum(f.t, f.b)
    GJ = G * hi * lo ** 3 / 3 * (1 - 0.63 * lo / hi)
    ph = 12 * EI / (5 / 6 * G * f.t * f.b * L ** 2)
    k = np.zeros((len(L), 6, 6))
    a = EI / (L ** 3 * (1 + ph))                       # local order: v, twist, slope at both ends
    for i, j, v in ((0, 0, 12), (0, 2, 6 * L), (0, 3, -12), (0, 5, 6 * L), (2, 2, (4 + ph) * L * L), (2, 3, -6 * L),
                    (2, 5, (2 - ph) * L * L), (3, 3, 12), (3, 5, -6 * L), (5, 5, (4 + ph) * L * L)):
        k[:, i, j] = k[:, j, i] = a * v
    k[:, 1, 1] = k[:, 4, 4] = GJ / L
    k[:, 1, 4] = k[:, 4, 1] = -GJ / L
    T = np.zeros((len(L), 6, 6))                       # twist = c rx + s rz, slope = -s rx + c rz
    for o in (0, 3):
        T[:, o, o] = 1
        T[:, o + 1, o + 1], T[:, o + 1, o + 2], T[:, o + 2, o + 1], T[:, o + 2, o + 2] = c, s, -s, c
    K = np.einsum('iba,ibc,icd->iad', T, k, T)
    A = np.zeros((3 * n, 3 * n))
    np.add.at(A, (f.dof[:, :, None], f.dof[:, None, :]), K)
    held = np.zeros(3 * n, bool)
    for b in base_nodes:
        held[3 * b:3 * b + 3] = True
    held[3 * np.asarray(rail, int)] = True
    free = np.flatnonzero(~held)
    rhs = np.zeros(3 * n)
    rhs[3 * load_node] = 1.0
    u = np.zeros(3 * n)
    u[free] = np.linalg.solve(A[np.ix_(free, free)], rhs[free])
    return 1.0 / u[3 * load_node]
