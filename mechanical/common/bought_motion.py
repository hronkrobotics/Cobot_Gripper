"""Bought motion parts: MGN rails and blocks, ball bearings, spur gears and racks. Own models, drawn from datasheet dimensions.
Run: python bought_motion.py <name> ... | all | list | check      needs build123d (check also needs trimesh and manifold3d)
Writes step/<name>.step next to this file. All lengths in mm. Nothing here was measured on a real part.

Origins
  rail, block   middle of the length, bottom face of the RAIL, X along the rail, Z up. One frame places both.
  bearing       centre, axis Z
  pinion        axis Z, face at z = 0, teeth upward, a tooth SPACE centred on +X
  rack          pitch line through the origin, X along the rack, teeth toward +Z, a TOOTH centred at x = 0, mid face width at y = 0

New sizes: rail('mgn9', 110), pinion(1, 30, 10, 8), rack(1, 60, 10, 12, 11), bearing(6, 15, 5, ...). save(name, solids) writes the STEP file."""
import copy
import math
import os
import sys

from build123d import Align, Axis, Color, Compound, Cone, Cylinder, Edge, Face, Location, Plane, Pos, Rot, Sphere, Torus, Vector, Wire, export_step, extrude, revolve

HERE = os.path.dirname(os.path.abspath(__file__))
CC = (Align.CENTER, Align.CENTER, Align.MIN)
STEEL, DARK, BLACK, GREEN, SHIELD = Color(.72, .73, .75), Color(.30, .31, .33), Color(.10, .10, .11), Color(.10, .38, .24), Color(.80, .81, .83)
OXIDE, CAGE, SEAL = Color(.20, .20, .22), Color(.62, .47, .28), Color(.70, .10, .12)      # HIWIN blocks: green caps, red seals (West3D: all black)
cyl = lambda r, h, z=0: Pos(0, 0, z) * Cylinder(r, h, align=CC)


def tag(s, name, color):
    s = copy.deepcopy(s)                                               # own geometry: STEP export merges solids that share one shape and keeps only the last name
    s.label, s.color = name, color
    return s


def face(plane, loop):
    """closed outline -> face. loop: ('M', p), ('L', p), ('A', mid, p) arc, ('S', [p, ...]) smooth curve; p = (u, v) in the plane"""
    w = lambda q: plane.from_local_coords(Vector(q[0], q[1], 0))
    cur = first = loop[0][1]
    edges = []
    for g in loop[1:]:
        end = g[1][-1] if g[0] == 'S' else g[-1]
        if g[0] == 'L':
            if math.dist(cur, end) > 1e-6:
                edges.append(Edge.make_line(w(cur), w(end)))
        elif g[0] == 'A':
            edges.append(Edge.make_three_point_arc(w(cur), w(g[1]), w(end)))
        else:
            edges.append(Edge.make_spline([w(cur)] + [w(q) for q in g[1]]))
        cur = end
    if math.dist(cur, first) > 1e-6:
        edges.append(Edge.make_line(w(cur), w(first)))
    f = Face(Wire(edges))
    return f if f.normal_at().dot(plane.z_dir) > 0 else -f


def bar(loop, x0, x1):
    """outline in (y, z) pulled along X from x0 to x1"""
    return extrude(face(Plane.YZ.offset(x0), loop), amount=x1 - x0, dir=(1, 0, 0))


def one(s):
    q = s.solids()
    if len(q) != 1:
        raise ValueError(f'expected one solid, got {len(q)}')
    return q[0]


# ---------------------------------------------------------------- MGN rails and blocks
# Table values: HIWIN GW-11-5-EN tables 3.79 and 3.81. The shapes between them (groove, chamfers, block opening) are scaled from the
# drawing of MGN07/09/12 on page 97 of the same file, which is drawn to the MGN9 proportions: about +/-0.05 mm for MGN9.
RAIL = {
    'mgn9': dict(W=9.0, H=6.5, D=6.0, h=3.5, d=3.5, P=20.0, Emin=5.0, Emax=15.0, kg_m=0.38, zg=4.52, k=1.0, screw='M3'),
    'mgn12': dict(W=12.0, H=8.0, D=6.0, h=4.5, d=3.5, P=25.0, Emin=5.0, Emax=20.0, kg_m=0.65, zg=5.56, k=4 / 3, screw='M3'),
}
# Lmax: HIWIN US file, longest length with screws and seal lips. Keep this much free, the model is drawn with L
BLOCK = {
    'mgn9c': dict(rail='mgn9', H=10.0, H1=2.0, W=20.0, B=15.0, C=10.0, L1=18.9, L=28.9, Lmax=29.9, thread=3.0, H2=1.8, Gn=1.4, g=16),
    'mgn9h': dict(rail='mgn9', H=10.0, H1=2.0, W=20.0, B=15.0, C=16.0, L1=29.9, L=39.9, Lmax=40.9, thread=3.0, H2=1.8, Gn=1.4, g=26),
    'mgn12h': dict(rail='mgn12', H=13.0, H1=3.0, W=27.0, B=20.0, C=20.0, L1=32.4, L=45.4, Lmax=45.8, thread=3.5, H2=2.5, Gn=2.0, g=54),
}


def hole_positions(kind, L, first_hole=None):
    """x of the rail screws, from the middle of the rail. first_hole = distance from the -X end to the first hole centre.
    Without it: HIWIN's rule, as many holes as fit with at least Emin at both ends, placed symmetrically"""
    r = RAIL[kind]
    n = int((L - 2 * r['Emin']) / r['P'] + 1e-9) + 1
    if first_hole is None:
        first_hole = (L - (n - 1) * r['P']) / 2
    out, x = [], first_hole
    while x <= L - r['Emin'] + 1e-9:
        out.append(round(x - L / 2, 4))
        x += r['P']
    return out


def rail(kind='mgn9', L=150.0, first_hole=None):
    r = RAIL[kind]
    w, H, k, zg = r['W'] / 2, r['H'], r['k'], r['zg']
    c, R, yc = 0.4 * k, 0.96 * k, w + 0.25 * k                        # corner chamfer, ball groove radius and centre
    m = math.sqrt(R * R - (w - yc) ** 2)                               # half height of the groove mouth
    y1, y2, h2 = w - 0.58 * k, w - 1.19 * k, 0.36 * k                   # clearance slot behind the ball groove
    h1 = math.sqrt(R * R - (y1 - yc) ** 2)
    a = math.atan2((m + h1) / 2, -(yc - (w + y1) / 2))
    mid = (yc + R * math.cos(a), R * math.sin(a))
    L_ = lambda *q: ('L', q)
    p0 = (w - c, 0)
    half = [L_(w, c), L_(w, zg - m), ('A', (mid[0], zg - mid[1]), (y1, zg - h1)), L_(y2 + 0.08, zg - h2 - 0.06), L_(y2, zg - h2 + 0.02),
            L_(y2, zg + h2 - 0.02), L_(y2 + 0.08, zg + h2 + 0.06), L_(y1, zg + h1), ('A', (mid[0], zg + mid[1]), (w, zg + m)), L_(w, H - c), L_(w - c, H)]
    # small mark groove on the bottom, on the -Y side: it shows the reference edge
    um, rm = -1.80 * k, 0.39 * k
    loop = [('M', (um - rm, 0)), ('A', (um, 0.22 * k), (um + rm, 0)), ('L', p0)] + half
    ends, flip = [p0] + [g[-1] for g in half], lambda q: (-q[0], q[1])
    loop.append(('L', flip(ends[-1])))
    for i in range(len(half) - 1, -1, -1):                             # the same side again, mirrored and backwards
        g, to = half[i], flip(ends[i])
        loop.append(('L', to) if g[0] == 'L' else ('A', flip(g[1]), to))
    b = bar(loop, -L / 2, L / 2)
    e = 0.4
    for s in (1, -1):                                                  # end chamfers, top and bottom
        for z, t in ((H, -1), (0, 1)):
            tri = [('M', (s * L / 2, z)), ('L', (s * (L / 2 - e), z)), ('L', (s * L / 2, z + t * e))]
            b -= extrude(face(Plane.XZ, tri), amount=w + 1, both=True)
    for x in hole_positions(kind, L, first_hole):
        t = cyl(r['d'] / 2, H + 2, -1) + cyl(r['D'] / 2, r['h'] + 1, H - r['h'])
        t += Pos(0, 0, H - 0.3) * Cone(r['D'] / 2, r['D'] / 2 + 0.5, 0.5, align=CC)
        t += Pos(0, 0, -0.2) * Cone(r['d'] / 2 + 0.5, r['d'] / 2, 0.5, align=CC)
        b -= Pos(x, 0, 0) * t
    return [tag(one(b), f'{kind.upper()} rail {L:g}', STEEL)]


def _ears(W, H, H1, ct, cb, yi, zi, top=None):
    """block section: outer W x (H1..H), chamfers ct (top) and cb (bottom), rail opening half width yi, ceiling zi; top = (half width, depth) of a relief"""
    w = W / 2
    out = [('M', (yi, H1)), ('L', (w - cb, H1)), ('L', (w, H1 + cb)), ('L', (w, H - ct)), ('L', (w - ct, H))]
    if top:
        u, d = top
        out += [('L', (u, H)), ('L', (u - d, H - d)), ('L', (-u + d, H - d)), ('L', (-u, H))]
    out += [('L', (-w + ct, H)), ('L', (-w, H - ct)), ('L', (-w, H1 + cb)), ('L', (-w + cb, H1)), ('L', (-yi, H1))]
    return out, [('L', (-yi, zi)), ('L', (yi, zi))]


def block(name='mgn9c'):
    b, r = BLOCK[name], RAIL[BLOCK[name]['rail']]
    k, ky, w, zg = r['k'], b['W'] / 20.0, r['W'] / 2, r['zg']
    H, H1, W, L1, L = b['H'], b['H1'], b['W'], b['L1'], b['L']
    kz = (H - r['H']) / 3.5                                            # height above the rail compared with MGN9
    X1, X2, seal = L1 / 2, L / 2, 1.0 * k
    # steel body. The opening inside the body is not in the catalogue: 0.4 beside and 0.5 above the rail are assumed
    yi, zi = w + 0.4 * k, r['H'] + 0.5 * kz
    outer, inner = _ears(W, H, H1, 0.52 * ky, 0.52 * ky, yi, zi, (4.92 * ky, 0.28 * kz))
    body = bar(outer + inner, -X1, X1)
    for s in (1, -1):
        body -= Pos(-X1 - 1, s * (w + 0.25 * k), zg) * Rot(0, 90, 0) * Cylinder(0.96 * k, L1 + 2, align=CC)          # ball groove
    body -= Pos(-X1 - 1, -W / 2 - 0.12 * k, H - 4.5 * kz) * Rot(0, 90, 0) * Cylinder(0.33 * k, L1 + 2, align=CC)     # mark on the reference side
    drill = b['thread'] + 0.75
    for x in (1, -1):
        for y in (1, -1):
            t = cyl(1.25, drill + 1, -drill) + Pos(0, 0, -drill - 0.72) * Cone(0.0, 1.25, 0.72, align=CC) + Pos(0, 0, -0.25) * Cone(1.25, 1.75, 0.5, align=CC)
            body -= Pos(x * b['C'] / 2, y * b['B'] / 2, H) * t
    ys, zs, rs = 5.01 * ky, H - 1.77 * kz, 1.49 * ky                   # end screws: place and head radius
    sh = 0.8 * ky
    for x in (1, -1):
        for y in (1, -1):
            body -= Pos(x * (X1 - 2.5), y * ys, zs) * Rot(0, 90 * x, 0) * Cylinder(sh, 4, align=CC)
    n = name.upper()
    out = [tag(one(body), n + ' steel body', STEEL)]
    # plastic end caps and end seals: contour a little inside the steel, seal opening 0.3 from the rail
    Wc, Hc = W - 0.34 * ky, H - 0.28 * kz
    co, ci = _ears(Wc, Hc, H1, 0.99 * ky, 0.6 * ky, w + 0.82 * k, r['H'] + 0.81 * kz)
    lip = 0.5 * k
    ysl, zsl = w + 0.30 * k, r['H'] + 0.31 * kz
    so, _ = _ears(Wc, Hc, H1, 0.99 * ky, 0.6 * ky, ysl, zsl)
    si = [('L', (-ysl, zg - lip)), ('A', (-ysl + lip, zg), (-ysl, zg + lip)), ('L', (-ysl, zsl - 0.3)), ('L', (-ysl + 0.3, zsl)), ('L', (ysl - 0.3, zsl)), ('L', (ysl, zsl - 0.3)),
          ('L', (ysl, zg + lip)), ('A', (ysl - lip, zg), (ysl, zg - lip))]
    cap0, seal0 = bar(co + ci, X1, X2 - seal), bar(so + si, X2 - seal, X2)
    notch, rec = 1.71 * ky, 0.6 * k                                    # recess for the screw head, open at the top
    port = Pos(X2 - seal - 2.5, 0, H - b['H2']) * Rot(0, 90, 0) * Cylinder(b['Gn'] / 2, 6, align=CC)
    cap0, seal0 = cap0 - port, seal0 - port
    screws, Ls = [], X2 - rec - X1 + 2.4                               # shank length: through seal and cap, 2.4 into the steel
    for y in (1, -1):
        hole = Pos(X1 - 1, y * ys, zs) * Rot(0, 90, 0) * Cylinder(sh, 9, align=CC)
        cap0, seal0 = cap0 - hole, seal0 - hole
        seal0 -= Pos(X2 - rec, y * ys, zs) * Rot(0, 90, 0) * Cylinder(notch, 2, align=CC)
        seal0 -= extrude(face(Plane.YZ.offset(X2 - rec), [('M', (y * ys - notch, zs)), ('L', (y * ys + notch, zs)), ('L', (y * ys + notch, H)), ('L', (y * ys - notch, H))]),
                         amount=2, dir=(1, 0, 0))
        ht = rec - 0.1
        s = cyl(sh, Ls) + cyl(rs, ht, Ls)
        for a in (45, 135):                                            # cross slot
            q = extrude(face(Plane.XY, [('M', (-0.72 * rs, -0.2 * rs)), ('L', (0.72 * rs, -0.2 * rs)), ('L', (0.72 * rs, 0.2 * rs)), ('L', (-0.72 * rs, 0.2 * rs))]), amount=1)
            s -= Pos(0, 0, Ls + ht - 0.35 * k) * Rot(0, 0, a) * q
        screws.append(Pos(X1 - 2.4, y * ys, zs) * Rot(0, 90, 0) * one(s))
    for x, nm in ((0, '+X'), (180, '-X')):
        t = Rot(0, 0, x)
        out += [tag(one(t * one(cap0)), f'{n} end cap {nm}', GREEN), tag(one(t * one(seal0)), f'{n} end seal {nm}', SEAL)]
        out += [tag(one(t * s), f'{n} end screw', STEEL) for s in screws]
    return out


# ---------------------------------------------------------------- ball bearings
# nb, db: ball count and diameter; di: largest shaft shoulder that stays clear of the shield; Do: smallest housing shoulder on the outer ring
BEARING = {
    'b625': dict(d=5, D=16, B=5, r=.3, nb=7, bd=2.778, di=7.5, Do=13.8, C0r=670, g=4.86),
    'b626': dict(d=6, D=19, B=6, r=.3, nb=6, bd=3.5, di=8.5, Do=16.5, C0r=885, g=7.94),
    'bmr115': dict(d=5, D=11, B=4, r=.15, nb=8, bd=1.588, di=6.3, Do=9.8, C0r=276, g=1.5),
    'b688': dict(d=8, D=16, B=5, r=.2, nb=9, bd=2.381, di=10.2, Do=14.2, C0r=710, g=4.02),
    'b695': dict(d=5, D=13, B=4, r=.2, nb=8, bd=2.0, di=6.6, Do=11.2, C0r=430, g=2.5),
    'b6805': dict(d=25, D=37, B=7, r=.3, nb=16, bd=3.5, di=27.0, Do=35.0, C0r=3150, g=21),
}
_NAMES = dict(b625='625-2Z', b626='626-2Z', bmr115='MR115-2Z', b688='688-2Z', b695='695-2Z', b6805='6805-2Z')


def _turn(pts):
    return revolve(face(Plane.XZ, [('M', pts[0])] + [('L', q) for q in pts[1:]]), Axis.Z)


def bearing(d, D, B, r, nb, bd, di, Do, name='bearing', **_):
    """shielded deep groove bearing. Rings with lands and shield steps, one groove each, balls and two shields. The cage is not drawn"""
    b, m, a = B / 2, (d + D) / 4, bd / 2                               # half width, ball circle radius, ball radius
    li, lo = m - 0.6 * a, m + 0.6 * a                                  # ring lands beside the balls (calculated, not in the datasheet)
    li, lo = max(li, di / 2 + 0.05), min(lo, Do / 2 - 0.05)
    t, s = 0.2, 0.15                                                   # shield thickness and how deep it sits
    st = s + t + 0.1
    inner = _turn([(d / 2 + r, -b), (di / 2, -b), (di / 2, -b + st), (li, -b + st), (li, b - st), (di / 2, b - st), (di / 2, b), (d / 2 + r, b), (d / 2, b - r), (d / 2, -b + r)])
    outer = _turn([(D / 2 - r, -b), (D / 2, -b + r), (D / 2, b - r), (D / 2 - r, b), (Do / 2, b), (Do / 2, b - s - t), (lo, b - s - t), (lo, -b + s + t), (Do / 2, -b + s + t), (Do / 2, -b)])
    groove = Torus(m, a + 0.01)
    inner, outer = one(inner - groove), one(outer - groove)
    out = [tag(inner, name + ' inner ring', STEEL), tag(outer, name + ' outer ring', STEEL)]
    for z in (b - s - t, -b + s):
        out.append(tag(one(cyl(Do / 2, t, z) - cyl(di / 2 + 0.12, t + 2, z - 1)), name + ' shield', SHIELD))
    for i in range(nb):
        q = 2 * math.pi * i / nb
        out.append(tag(one(Pos(m * math.cos(q), m * math.sin(q), 0) * Sphere(a)), name + ' ball', STEEL))
    return out


# 7000A pair: 30 degrees, back to back (DB). Ball size and count are not in the pages read: 9 balls of 4.763 are assumed
AC = dict(d=10, D=26, B=8, r=.3, r1=.15, ang=30.0, nb=9, bd=4.763, da=12.5, Da=23.5, a0=18.4)


def b7000():
    """two 7000 angular contact bearings back to back, centre of the pair at the origin (z -8 to +8). Open, with a plain cage"""
    p, out = AC, []
    d, D, B, m, a = p['d'] / 2, p['D'] / 2, p['B'], (p['d'] + p['D']) / 4, p['bd'] / 2
    r, r1 = p['r'], p['r1']
    ihi, ilo = m - 0.45 * a, m - 0.92 * a                              # inner ring: high shoulder outside, low shoulder at the middle of the pair
    ohi, olo = m + 0.45 * a, m + 0.92 * a
    zc = B / 2
    tor = Pos(0, 0, zc) * Torus(m, a + 0.01)
    # upper bearing, back face at z = 0. The load line runs outward and toward the back face
    inner = one(_turn([(d + r1, 0), (ilo, 0), (ilo, zc), (ihi, zc), (ihi, B), (d + r, B), (d, B - r), (d, r1)]) - tor)
    outer = one(_turn([(D - r, 0), (D, r), (D, B - r1), (D - r1, B), (olo, B), (olo, zc), (ohi, zc), (ohi, 0)]) - tor)
    cage = _turn([(m - 0.42 * a, 1.0), (m + 0.42 * a, 1.0), (m + 0.42 * a, B - 0.9), (m - 0.42 * a, B - 0.9)])
    balls = []
    for i in range(p['nb']):
        q = 2 * math.pi * i / p['nb']
        c = Pos(m * math.cos(q), m * math.sin(q), zc)
        cage -= c * Rot(0, 0, math.degrees(q)) * Rot(0, 90, 0) * Cylinder(a + 0.1, 8)          # drilled pocket
        balls.append(one(c * Sphere(a)))
    cage = one(cage)
    for side, f in (('upper', Location()), ('lower', Rot(180, 0, 0))):
        out += [tag(one(f * inner), f'7000 inner ring {side}', STEEL), tag(one(f * outer), f'7000 outer ring {side}', STEEL), tag(one(f * cage), f'7000 cage {side}', CAGE)]
        out += [tag(one(f * q), '7000 ball', STEEL) for q in balls]
    return out


# ---------------------------------------------------------------- spur gears and racks, 20 degrees, standard full depth
ALPHA = math.radians(20)
THIN = 0.06                 # every tooth is this much thinner on the pitch line (mm). Pinion + rack = 0.12 play along the pitch line
RHO_F = 0.38                # tip radius of the cutting tool, times the module
inv = lambda x: math.tan(x) - x


def _space(m, z, thin, rho=RHO_F, n_f=9, n_i=9):
    """half of one tooth space in polar form, from the root to the tip: (angle from the space centre, radius) for the fillet and for the involute"""
    r, ra, rb = m * z / 2, m * z / 2 + m, m * z / 2 * math.cos(ALPHA)
    ro = rho * m
    yc = 1.25 * m - ro                                                 # tool tip corner: depth and half width of its centre
    xc = (math.pi * m / 4 + thin / 2) - yc * math.tan(ALPHA) - ro / math.cos(ALPHA)
    f0, f1 = -xc / r, (yc / math.tan(ALPHA) - xc) / r
    fil = []
    for i in range(n_f):
        f = f0 + (f1 - f0) * (i / (n_f - 1)) ** 1.6
        cx, cy = xc + r * f, -yc
        q = math.hypot(cx, cy)
        px, py = cx + ro * cx / q, r + cy + ro * cy / q                # the envelope of the tool corner while the gear rolls
        fil.append((math.atan2(px, py) - f, math.hypot(px, py)))
    dp = (math.pi * m / 2 + thin) / 2 / r
    rf = fil[-1][1]                                                    # the involute starts where the tool corner leaves the flank
    s0, s1 = math.sqrt(max(rf * rf - rb * rb, 0)), math.sqrt(ra * ra - rb * rb)
    invo = []
    for i in range(n_i):
        s = s0 + (s1 - s0) * i / (n_i - 1)
        R = math.hypot(rb, s)
        invo.append((dp + inv(math.acos(min(1, rb / R))) - inv(ALPHA), R))
    gap = abs(invo[0][0] - fil[-1][0]) * rf
    if gap > 2e-3:
        raise ValueError(f'fillet and flank do not meet: {gap:.4f} mm (undercut gear?)')
    fil[-1] = invo[0]
    return fil, invo


def pinion(m=1.0, z=24, width=10.0, bore=8.0, hub_d=0, hub_l=0, thin=THIN, c=0.5, name=None):
    """spur gear with true involute flanks and the root curve that a rack-type cutter leaves. hub toward +Z"""
    fil, invo = _space(m, z, thin)
    P = lambda a, R: (R * math.cos(a), R * math.sin(a))
    step, loop = 2 * math.pi / z, []
    tipmid = step / 2
    for i in range(z):
        o = i * step
        if not loop:
            loop.append(('M', P(o - invo[-1][0], invo[-1][1])))
        loop.append(('S', [P(o - a, R) for a, R in invo[::-1][1:]]))
        loop.append(('S', [P(o - a, R) for a, R in fil[::-1][1:]]))
        a0, R0 = fil[0]
        if a0 > 1e-6:
            loop.append(('A', P(o, R0), P(o + a0, R0)))
        loop.append(('S', [P(o + a, R) for a, R in fil[1:]]))
        loop.append(('S', [P(o + a, R) for a, R in invo[1:]]))
        a1, R1 = invo[-1]
        end = P(o + step - a1, R1) if i < z - 1 else loop[0][1]
        loop.append(('A', P(o + tipmid, R1), end))
    g = extrude(face(Plane.XY, loop), amount=width)
    top = width
    if hub_l:
        g += cyl(hub_d / 2, hub_l + 0.5, width - 0.5)
        top += hub_l
    g -= cyl(bore / 2, top + 2, -1)
    if c:
        g -= Pos(0, 0, -0.01) * Cone(bore / 2 + c + 0.01, bore / 2, c + 0.01, align=CC)
        g -= Pos(0, 0, top - c) * Cone(bore / 2, bore / 2 + c + 0.01, c + 0.01, align=CC)
    return [tag(one(g), name or f'Pinion m{m:g} z{z}', OXIDE)]


def rack(m=1.0, L=98.0, width=10.0, height=12.0, pitch_h=11.0, thin=THIN, side_holes=(), hole=(2.5, 4.5, 3.0), name=None):
    """straight rack. side_holes = [(x, z), ...] threaded holes in the +Y face, hole = (tapping diameter, thread depth, thread size)"""
    p, zt, zr, rf = math.pi * m, height - pitch_h, -1.25 * m, RHO_F * m
    half = (p / 2 - thin) / 2                                          # half tooth on the pitch line
    ta = math.tan(ALPHA)
    ht, hr = half - zt * ta, half - zr * ta                            # half width at the tip and at the root line
    t = rf * math.tan((math.pi / 2 - ALPHA) / 2)                       # root fillet: tangent length
    e1 = (hr - t * math.sin(ALPHA), zr + t * math.cos(ALPHA))          # on the flank
    e2 = (hr + t, zr)                                                  # on the root
    cc = (hr + t, zr + rf)
    a = math.radians(270 - (90 - 20) / 2)
    mid = (cc[0] + rf * math.cos(a), cc[1] + rf * math.sin(a))
    n = int(math.ceil(L / 2 / p)) + 1
    x0, x1 = -(n + 0.5) * p, (n + 0.5) * p
    loop = [('M', (x0, -pitch_h)), ('L', (x0, zr))]
    for i in range(-n, n + 1):
        o = i * p
        loop += [('L', (o - e2[0], e2[1])), ('A', (o - mid[0], mid[1]), (o - e1[0], e1[1])), ('L', (o - ht, zt)),
                 ('L', (o + ht, zt)), ('L', (o + e1[0], e1[1])), ('A', (o + mid[0], mid[1]), (o + e2[0], e2[1]))]
    loop += [('L', (x1, zr)), ('L', (x1, -pitch_h))]
    pl = Plane(origin=(0, width / 2, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    b = extrude(face(pl, loop), amount=width, dir=(0, -1, 0))
    b = b & _box(-L / 2, -width, -pitch_h - 2, L / 2, width, zt + 1)
    for x, z in side_holes:
        dt, depth, M = hole
        b -= Pos(x, width / 2, z) * Rot(90, 0, 0) * (cyl(dt / 2, depth + 1, -1) + Pos(0, 0, depth) * Cone(dt / 2, 0, dt / 2 * 0.577, align=CC)
                                                    + Pos(0, 0, -0.25) * Cone(M / 2 + 0.25, dt / 2, M / 2 + 0.25 - dt / 2, align=CC))
    return [tag(one(b), name or f'Rack m{m:g} x {L:g}', OXIDE)]


def _box(x0, y0, z0, x1, y1, z1):
    return extrude(face(Plane.XY.offset(z0), [('M', (x0, y0)), ('L', (x1, y0)), ('L', (x1, y1)), ('L', (x0, y1))]), amount=z1 - z0)


# ---------------------------------------------------------------- the parts
def _rail(kind, L):
    return lambda: rail(kind, L)


def _bear(n):
    return lambda: bearing(name=_NAMES[n], **BEARING[n])


PARTS = {
    'mgn9_rail_150': _rail('mgn9', 150.0), 'mgn9_rail_105': _rail('mgn9', 105.0), 'mgn9_rail_65': _rail('mgn9', 65.0), 'mgn12_rail_150': _rail('mgn12', 150.0),
    'mgn9c': lambda: block('mgn9c'), 'mgn9h': lambda: block('mgn9h'), 'mgn12h': lambda: block('mgn12h'),
    **{n: _bear(n) for n in BEARING}, 'b7000': b7000,
    'pinion_m1_24': lambda: pinion(1.0, 24, 10.0, 8.0, name='KHK SSA1-24'),
    'rack_m1_98': lambda: rack(1.0, 98.0, name='KHK SR1-100'),
    'rack_m1_300_hardened': lambda: rack(1.0, 95 * math.pi, side_holes=[(-90.0, -5.5), (90.0, -5.5)], name='JLCMC CALB-C2-JQ-1.0-300-GD'),
}

# Space that neighbours must keep. Rail coordinates: z from the rail bottom.
CLEARANCE = {
    'mgn9': dict(block_top=10.0, block_bottom=2.0, block_width=20.0, beside_rail=5.5, seal_to_rail=0.30, cap_to_rail=0.82, body_to_rail=0.40, seal_above_rail=0.31, max_screw_in_block=3.0, block_length_max=dict(mgn9c=29.9, mgn9h=40.9), rail_screw='M3 x 8 (US file) or M3 x 10 (EU file)'),
    'mgn12': dict(block_top=13.0, block_bottom=3.0, block_width=27.0, beside_rail=7.5, seal_to_rail=0.40, cap_to_rail=1.09, body_to_rail=0.53, seal_above_rail=0.44, max_screw_in_block=3.5, block_length_max=dict(mgn12h=45.8), rail_screw='M3 x 8 (US file) or M3 x 10 (EU file)'),
}
# Shoulders for shims, spacers and housings: ring = outside diameter of what touches the inner ring (min, max), seat = opening of what touches the outer ring (min, max).
# A value of None was not in the pages read.
SHOULDER = {
    'b625': dict(ring=(7.4, 7.5), seat=(13.8, 14.0), note='NSK 625ZZ1: db max 7.5, Db min 13.8. NSK 625 open: da min 7, Da max 14. SKF 625-2Z (read from mech_drive.md): shaft 7.4 to 8.3, housing max 13.6. A flat shim of 8 mm is inside SKF but above NSK: check that it clears the shield of the bearing you get'),
    'b626': dict(ring=(8.0, 8.5), seat=(16.5, 17.0), note='NSK 626ZZ1: db max 8.5, Db min 16.5. NSK 626 open: da min 8, Da max 17'),
    'bmr115': dict(ring=(None, 6.3), seat=(9.8, None), note='NSK MR115ZZ: db max 6.3, Db min 9.8'),
    'b688': dict(ring=(9.6, 10.2), seat=(14.2, 14.4), note='NSK 688AZZ1: db max 10.2, Db min 14.2. NSK 688A open: da min 9.6, Da max 14.4'),
    'b695': dict(ring=(6.6, 6.6), seat=(11.2, 11.4), note='NSK 695ZZ1: db max 6.6, Db min 11.2. NSK 695 open: da min 6.6, Da max 11.4'),
    'b6805': dict(ring=(27.0, 27.0), seat=(35.0, 35.0), note='NSK 6805ZZ: da 27 min and max, Da max 35'),
    'b7000': dict(ring=(12.5, None), seat=(None, 24.8), note='NSK 7000AWDB: da min 12.5, Db max 24.8 (outer faces of the pair)'),
}

# ---------------------------------------------------------------- catalogue: sources and buying lines (all read 2026-12-25)
DAY = '2026-12-25'
EU = 'https://damencnc.com/userdata/file/3455-3_HIWIN_MGN_and_MGW_Product_Catalog_2023.pdf'
US = 'https://s3.amazonaws.com/www.motionusa.com/hiwin/2025/MG%20Series-2025.pdf'
KS = 'https://khkgears.us/media/gqxbee2t/catalog-2025-spur-gears.pdf'
KR = 'https://khkgears.us/media/yzroimcg/catalog-2025-racks.pdf'
NSK = 'https://www.nsk.com/engineering/'
ALI = 'https://www.aliexpress.com/item/'


def buy(supplier, pn, link, price, pack, stock, note=''):
    return dict(supplier=supplier, part_number=pn, link=link, price=price, pack=pack, stock=stock, date=DAY, note=note)


_dk = lambda q: buy('DigiKey.ca', 'none found', f'https://www.digikey.ca/en/products/result?keywords={q}', '', '', 'search gave no result')
_W3 = 'price before the 10 % Christmas discount of that day; page set to Canada'
_LILY = 'LILY brand, made to replace HIWIN. '
_ALIC = buy('AliExpress', '1005012413419575', ALI + '1005012413419575.html', 'C$35.47 (150), C$32.51 (120), C$27.72 (70)', '1 rail + 1 MGN9C, sold as HIWIN (seller claim)', '77 (150), 80 (120)', 'lengths 50, 60, 70, 80, 90, 100, 120, 150 and more; other lengths on request to the seller; post C$12.49')
_ALIH = buy('AliExpress', '1005012405778395', ALI + '1005012405778395.html', 'C$36.95 (150)', '1 rail + 1 MGN9H, sold as HIWIN (seller claim)', '30 (150)', 'same lengths as the MGN9C listing of this seller; other lengths on request; post C$12.49')
_SETS9 = [
    buy('West3D', 'CNA1001 (MGN9C-1R-150)', 'https://west3d.com/products/west3d-printing-mgn9c-1r-150-linear-rails-with-carriages', 'C$25.00', '1 rail 150 + 1 MGN9C', 'can be ordered, no count shown', _W3),
    _ALIC,
    buy('AliExpress', '1005008351739767', ALI + '1005008351739767.html', 'C$142.68', '2 rails 150 + 4 blocks MGN9C or MGN9H, sold as HIWIN (seller claim)', '999', 'post C$14.31'),
    buy('Lily Bearing', 'MGN9C2R155Z0C', 'https://www.lily-bearing.com/products/mgn9c2r155z0c/', 'US$107.40', '1 rail 155 (8 holes, ends 7.5) + 2 MGN9C, class Z0', 'in stock, 3 to 7 days', _LILY + 'Its block is 30 long and its bottom is 2.2 above the rail bottom (HIWIN 28.9 and 2.0)'),
]


def _rail_entry(kind, L):
    r = RAIL[kind]
    x = hole_positions(kind, L)
    return dict(what=f'{kind.upper()} rail, {L:g} long', g=round(r['kg_m'] * L, 1), g_from='datasheet kg/m times length', mat='stainless',
                dims=f"{r['W']:g} wide, {r['H']:g} high, {len(x)} holes {r['D']:g} x {r['h']:g} deep / {r['d']:g} through, pitch {r['P']:g}, first hole {x[0] + L / 2:g} from the end; groove and chamfers scaled from the drawing",
                source=f'{EU} table 3.81 page 99, drawing page 97', buy=[])


CATALOG = {
    'mgn9_rail_150': _rail_entry('mgn9', 150.0), 'mgn9_rail_105': _rail_entry('mgn9', 105.0), 'mgn9_rail_65': _rail_entry('mgn9', 65.0), 'mgn12_rail_150': _rail_entry('mgn12', 150.0),
    'mgn9c': dict(what='MGN9C block', dims='20 wide, 28.9 long (steel 18.9), top 10 and bottom 2 above the rail bottom, four M3 x 3 deep at 15 x 10', g=16, g_from='datasheet (US file; the EU file rounds to 20)', mat='stainless',
                  source=f'{EU} table 3.79 page 97; mass {US} page 13', C0=2550, Cdyn=1860, moments_Nm='roll 11.8, pitch 7.4, yaw 7.4', buy=_SETS9),
    'mgn9h': dict(what='MGN9H block', dims='20 wide, 39.9 long (steel 29.9), top 10 and bottom 2 above the rail bottom, four M3 x 3 deep at 15 x 16', g=26, g_from='datasheet (US file; the EU file rounds to 30)', mat='stainless',
                  source=f'{EU} table 3.79 page 97; mass {US} page 13', C0=4020, Cdyn=2550, moments_Nm='roll 19.6, pitch 18.6, yaw 18.6',
                  buy=[buy('West3D', 'CNA0560 (MGN9H-1R-150)', 'https://west3d.com/products/west3d-printing-mgn9h-1r-300-350-400-linear-rails-with-carriages-cna', 'C$30.00', '1 rail 150 + 1 MGN9H, silver, H class', 'in stock, 115 units over all lengths', _W3),
                       _ALIH,
                       buy('AliExpress', '1005013355224238', ALI + '1005013355224238.html', 'C$99.38', '2 rails 150 + 2 MGN9H, sold as HIWIN (seller claim)', '998', 'post C$11.97')]),
    'mgn12h': dict(what='MGN12H block', dims='27 wide, 45.4 long (steel 32.4), top 13 and bottom 3 above the rail bottom, four M3 x 3.5 deep at 20 x 20', g=54, g_from='datasheet (US file; the EU file rounds to 50)', mat='stainless',
                   source=f'{EU} table 3.79 page 97; mass {US} page 13. Small shapes scaled up from MGN9', C0=5880, Cdyn=3720, moments_Nm='roll 38.2, pitch 36.3, yaw 36.3',
                   buy=[buy('West3D', 'BER3875170 (Berserker MGN12H-1R-170)', 'https://west3d.com/products/berserker-mgn12h-1r-300-350-400-linear-rails-viking-skis-with-carriages', 'C$30.00', '1 rail 170 + 1 MGN12H', 'can be ordered, no count shown', _W3),
                        buy('Lily Bearing', 'MGN12H1R145Z0C', 'https://www.lily-bearing.com/products/mgn12h1r145z0c/', 'US$83.66', '1 rail 145 (6 holes, ends 10) + 1 MGN12H, class Z0', 'in stock, 3 to 7 days', _LILY + 'Its block is 47.6 long (HIWIN 45.4)'),
                        buy('AliExpress', '1005008620982051', ALI + '1005008620982051.html', 'C$41.38', '1 rail 150 + 1 MGN12H, sold as HIWIN (seller claim)', 'not shown', 'lengths 60 to 585; post C$11.92')]),
}
for _n in ('mgn9_rail_150', 'mgn9_rail_105', 'mgn9_rail_65'):
    CATALOG[_n]['buy'] = _SETS9 if _n == 'mgn9_rail_150' else [_ALIC, _ALIH] + _SETS9[:1]
    if _n != 'mgn9_rail_150':
        CATALOG[_n]['buy_note'] = ('No seller lists exactly this length. Two AliExpress sets take other lengths on request, or cut a 120 or 150 (70 for the 65) with a cut-off wheel (hard steel). '
                                   'The hole places depend on the cut: set first_hole.')
_NO_MCM = ' McMaster-Carr rails of 9 mm width do NOT fit HIWIN blocks: 7917N3 is 5.5 high and 6725K93 is 6.0 high (HIWIN 6.5), each only for its own carriage.'
for _n in ('mgn9_rail_150', 'mgn9_rail_105', 'mgn9_rail_65'):
    CATALOG[_n]['buy_note'] = CATALOG[_n].get('buy_note', 'Hole places: 8 holes with 5 mm ends by the HIWIN rule. The product photo of the West3D CNA1001 rail also shows 8 holes with ends of about 5 mm (read from the photo, not measured). '
                              '7 holes with 15 mm ends is also allowed, so measure before drilling the plate. For that layout: rail("mgn9", 150, 15).') + _NO_MCM
CATALOG['mgn12_rail_150']['buy'] = CATALOG['mgn12h']['buy']

_KU = ALI + '1005008933221579.html'
_BEAR = {
    'b625': ('625-2Z ball bearing', f'{NSK}625zz1mc3-apn.html', [
        buy('DigiKey.ca', '1188-BEARING-625ZZ-ND', 'https://www.digikey.ca/en/products/detail/olimex-ltd/BEARING-625ZZ/21662104', 'C$1.30', 'each', '111'),
        buy('AliExpress', '1005008933221579, 625zz', _KU, 'C$8.72', '20', '198'),
        buy('McMaster-Carr', '6153K15', 'https://www.mcmaster.com/6153K15/', 'US$11.57', 'each', 'in stock', '440C stainless, static rating 845 N (190 lb) by McMaster')]),
    'b626': ('626-2Z ball bearing', f'{NSK}products/bearings/ball-bearings/deep-groove-ball-bearings/extra-small-ball-bearings-and-miniature-ball-bearings-metric-series/626zz1mc3-apn.html', [
        _dk('626ZZ'),
        buy('McMaster-Carr', '6153K26', 'https://www.mcmaster.com/6153K26/', 'US$15.24', 'each', 'in stock', '440C stainless, static rating only 667 N (150 lb)'),
        buy('AliExpress', '1005008933221579, 626zz', _KU, 'C$8.29', '10', 'count not read')]),
    'bmr115': ('MR115-2Z ball bearing', f'{NSK}mr115zzmc5-apn.html', [
        _dk('MR115ZZ'),
        buy('McMaster-Carr', '7804K107', 'https://www.mcmaster.com/7804K107/', 'US$7.57', 'each', 'in stock', '440C stainless, trade number 115-2Z, static rating 245 N (55 lb)'),
        buy('AliExpress', '32822477188', ALI + '32822477188.html', 'C$5.70', '10', '1813')]),
    'b688': ('688-2Z ball bearing', 'https://www.nsk.com/am-en/engineering/688azz1mc3-apn.html', [
        buy('DigiKey.ca', 'FIT0238-ND (DFRobot FIT0238)', 'https://www.digikey.ca/en/products/detail/dfrobot/FIT0238/7067697', 'C$6.77', 'pack count not stated, the picture shows a stack', 'not kept in stock, 9 weeks'),
        buy('McMaster-Carr', '7804K117', 'https://www.mcmaster.com/7804K117/', 'US$7.43', 'each', 'in stock', '440C stainless, static rating only 489 N (110 lb)'),
        buy('AliExpress', '1005008933221579, 688zz', _KU, 'C$8.02', '10', 'count not read')]),
    'b695': ('695-2Z ball bearing', f'{NSK}695zz1mc3-apn.html', [
        buy('DigiKey.ca', 'none found', 'https://www.digikey.ca/en/products/result?keywords=695ZZ', '', '', 'only the flanged F695ZZ is listed', 'not the same part'),
        buy('McMaster-Carr', '7804K108', 'https://www.mcmaster.com/7804K108/', 'US$7.11', 'each', 'in stock', '440C stainless, static rating 400 N (90 lb)')]),
    'b6805': ('6805-2Z ball bearing', f'{NSK}6805zz-apn.html', [
        _dk('6805ZZ'),
        buy('McMaster-Carr', '5972K158', 'https://www.mcmaster.com/5972K158/', 'US$12.47', 'each', 'in stock'),
        buy('AliExpress', '1005012665254305, 6805ZZ', ALI + '1005012665254305.html', 'C$25.18', '5', '2000', '10 pieces cost C$42.18; the "Germany ABEC-9" in the title is a seller claim')]),
}
for _n, (_w, _s, _b) in _BEAR.items():
    _q, _h = BEARING[_n], SHOULDER[_n]
    CATALOG[_n] = dict(what=_w, dims=f"{_q['d']} x {_q['D']} x {_q['B']}, {_q['nb']} balls of {_q['bd']:g}", g=_q['g'], g_from='datasheet (NSK)', mat='steel', C0r=_q['C0r'], shoulder=_h, source=_s, buy=_b)
CATALOG['b7000'] = dict(what='7000A angular contact pair, back to back', dims='10 x 26 x 16 (two of 8), 30 degrees, load centres 18.4 apart; 9 balls of 4.763 assumed', g=38, g_from='datasheet (NSK 7000AWDB)', mat='steel',
                        C0r=5200, shoulder=SHOULDER['b7000'], source=f'{NSK}7000awdb-apn.html (30 degrees, static rating of the pair 5200 N)',
                        buy=[buy('AliExpress', '1005007452726465, 7000, DB', ALI + '1005007452726465.html', 'C$16.28', '1 pair', '39', 'choose DB, the page opens on DT; "AC" normally means 25 degrees, not 30; P5 is a seller claim'),
                             buy('McMaster-Carr', 'none found', 'https://www.mcmaster.com/products/angular-contact-ball-bearings/shaft-diameter~10-mm/', '', '', 'no 7000 on the 10 mm page')])
CATALOG['pinion_m1_24'] = dict(
    what='KHK SSA1-24 spur gear, module 1, 24 teeth, 20 degrees, no hub, not hardened', dims='bore 8 H7, pitch 24, outside 26, face 10, no hub, plain S45C under 194 HB', g=32, g_from='datasheet', mat='steel',
    source=f'{KS} catalogue page 142 and https://catalog.khkgears.us/item/spur-gears/hubless-spur-gears-ssa/ssa1-24', backlash='datasheet 0.08 to 0.18, normal direction, two equal gears', bending_Nm=7.47, surface_Nm=0.49, surface_Nm_hardened=2.36,
    choice='SSA1-24: hubless, bore 8, face 10. SSA1-24H: same, hardened (made to order). SSAY1-24: hubless, bore 6, face 6, plain; SSAY1-24H hardened. SS1-24: hub 20 x 10, bore 8, plain; SS1-24A: same with bore 6 and M4 set screw. '
           'SSAG1-24 does not exist in the 2025 catalogue: the ground, hardened hubless series starts at 25 teeth.',
    buy=[buy('KHK USA', 'SSA1-24', 'https://catalog.khkgears.us/item/spur-gears/hubless-spur-gears-ssa/ssa1-24', 'US$12.83', 'each', '6 on hand, more in 4 weeks', 'the hardened SSA1-24H is made to order and cannot be returned; its price was not read'),
         buy('Zoro', 'G404669893', 'https://www.zoro.com/khk-usa-hubless-steel-spur-gears-ssa1-24/i/G404669893/', 'US$15.59', 'each', 'not read')])
CATALOG['rack_m1_98'] = dict(
    what='KHK SR1-100 rack, module 1, not hardened', dims='98 long, 10 wide, 12 high, pitch line 11 above the bottom, 29 effective teeth, sawn ends, no mounting holes, S45C', g=85, g_from='datasheet', mat='steel',
    source=f'{KR} catalogue page 244 and https://catalog.khkgears.us/item/racks/steel-racks-sr/sr1-100', backlash='datasheet 0.04 to 0.21 along the pitch line with a KHK pinion (2025 PDF); the KHK USA web page says 0 to 0.11. Models: 0.12 along the pitch line (0.113 normal), half on each part', bending_N=958, surface_N=177,
    buy=[buy('KHK USA', 'SR1-100', 'https://catalog.khkgears.us/item/racks/steel-racks-sr/sr1-100', 'US$14.64', 'each', '7 on hand, more in 2 weeks')])
CATALOG['rack_m1_300_hardened'] = dict(
    what='JLCMC CALB-C2-JQ-1.0-300-GD rack, module 1, S45C hardened to HRC 40 to 45', dims='298.45 long (95 teeth, ends in the middle of a space), 10 wide, 12 high, pitch line 11, two M3 x 4.5 side holes 180 apart, 5.5 above the bottom',
    g=255, g_from='model volume 32500 mm3 times 7.85 (the maker gives no mass; KHK SR1-300, 303 long, is 260)', mat='steel',
    source='https://jlcmc.com/product/s/C06/CALB/straight-rack (maker drawing 19.CALB on that page, 3 pages)',
    also='The same drawing lists CALB-C2-JP: also HRC 40 to 45, cut to any length from 20 to 480 (the page allows 500) with no holes or three M3 holes at places you choose (ZA, ZB bottom, ZC side, ZD countersunk side). CALB-C2-JP-1.0-ZC-L98-A19-B30-C30 (98 long, three M3 side holes 30 apart, first at 19) is US$4.85, backorder, ships in 4 days. '
         'Model of it: rack(1, 98, side_holes=[(-30, -5.5), (0, -5.5), (30, -5.5)]). Where the teeth sit relative to its ends is not stated.',
    buy=[buy('JLCMC', 'CALB-C2-JQ-1.0-300-GD', 'https://jlcmc.com/product/s/C06/CALB/straight-rack', 'US$7.62', 'each', 'backorder, ships in 4 days', 'page set to the United States, shipping estimate US$13.80; shipping to Canada not checked')])


# ---------------------------------------------------------------- output and checks
def save(name, solids, folder=None):
    folder = folder or os.path.join(HERE, 'step')
    os.makedirs(folder, exist_ok=True)
    c = Compound(label=name, children=solids)
    path = os.path.join(folder, name + '.step')
    export_step(c, path)
    bb, ok = c.bounding_box(), all(s.is_valid for s in c.solids())
    print(f'{name:22s} solids {len(c.solids()):2d}  valid {ok}  faces {len(c.faces()):4d}  vol {c.volume:9.1f} mm3  box', [round(v, 2) for v in (*bb.min, *bb.max)], flush=True)
    return path


def _mesh(shape, tol=0.002):
    import manifold3d as mf
    import numpy as np
    v, t = shape.tessellate(tol, 0.05)
    v = np.array([(q.X, q.Y, q.Z) for q in v], dtype=np.float64)
    _, first, back = np.unique(np.round(v, 6), axis=0, return_index=True, return_inverse=True)
    t = back.reshape(-1)[np.array(t)]
    t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
    m = mf.Manifold(mf.Mesh64(vert_properties=v[first], tri_verts=t.astype(np.uint64)))
    if m.status() != mf.Error.NoError or m.is_empty():
        raise ValueError(f'mesh problem: {m.status()}')
    return m


def check_mesh(m=1.0, z=24, da=0.0):
    """pinion on the rack: overlap volume over one tooth pitch of rolling, and the free play. Calculated on the models"""
    r = m * z / 2
    g, k = _mesh(pinion(m, z, 4.0, 8.0, c=0)[0]), _mesh(rack(m, 40.0, 10.0)[0])

    def over(turn, shift=0.0):
        # gear axis along Y; +X of the gear (a space) looks down at the rack tooth. turn in degrees rolls it, shift slides the rack
        q = g.translate([0, 0, -2]).rotate([0, 0, turn]).rotate([-90, 0, 0]).rotate([0, 90, 0]).translate([0, 0, r + da])
        return (q ^ k.translate([shift, 0, 0])).volume()
    s = 1 if over(3.0, r * math.radians(3.0)) < over(3.0, -r * math.radians(3.0)) else -1
    worst, plays = 0.0, []
    for i in range(13):
        a = 360 / z * i / 12
        x = s * r * math.radians(a)
        worst = max(worst, over(a, x))
        lim = []
        for d in (1, -1):
            lo, hi = 0.0, 0.5
            for _ in range(14):
                q = (lo + hi) / 2
                lo, hi = (q, hi) if over(a, x + d * q) < 1e-4 else (lo, q)
            lim.append(lo)
        plays.append(sum(lim))
    print(f'mesh m{m:g} z{z}, centre distance r + {da:g}: largest overlap {worst:.6f} mm3, play along the pitch line {min(plays):.4f} to {max(plays):.4f} mm')
    return worst, plays


def check_blocks():
    for n, b in BLOCK.items():
        rl, bl = rail(b['rail'], 75.0)[0], block(n)
        v = [(rl & s) for s in bl]
        over = sum(q.volume for q in v if q is not None and q.solids())
        near = min((rl.distance_to(s), s.label) for s in bl)
        own = 0.0
        for i, s in enumerate(bl):
            for t in bl[i + 1:]:
                q = s & t
                own += q.volume if q is not None and q.solids() else 0
        print(f'{n}: overlap with rail {over:.6f} mm3, nearest {near[0]:.3f} mm ({near[1]}), overlap inside the block {own:.6f} mm3')


def main(args):
    if args == ['list'] or not args:
        for n, c in CATALOG.items():
            print(f"{n:22s} {c['g']:7g} g  {c['what']}: {c['dims']}")
        return
    if args == ['check']:
        check_blocks()
        check_mesh()
        check_mesh(da=0.05)
        return
    for n in (PARTS if args == ['all'] else args):
        save(n, PARTS[n]())


if __name__ == '__main__':
    main(sys.argv[1:])
