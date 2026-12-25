"""Models of the bought parts, drawn from maker drawings (sources in README.md). Writes STEP files to step/.
Run: python make_bought.py [name ...]        needs build123d and bd_warehouse"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'design'))
import params as p                                                                      # noqa: E402
from build123d import (Align, Axis, Box, BuildPart, Circle, Color, Compound, Cylinder, Edge, Face, Helix, Location, Locations,    # noqa: E402
                       Mode, Plane, Polyline, Pos, PolarLocations, Rectangle, RectangleRounded, RegularPolygon, Rot, Solid, Sphere, Vector, Wire,
                       chamfer, export_step, extrude, fillet, make_face, revolve, sweep, Cone)
from bd_warehouse.thread import TrapezoidalThread                                        # noqa: E402

CC = (Align.CENTER, Align.CENTER, Align.MIN)
rad = lambda e: e.radius if e.geom_type.name == 'CIRCLE' else 0.0
cyl = lambda r, h, z=0: Pos(0, 0, z) * Cylinder(r, h, align=CC)
box = lambda x0, y0, z0, x1, y1, z1: Pos((x0 + x1) / 2, (y0 + y1) / 2, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=CC)
STEEL, BRASS, ALU, BLACK, DARK = Color(.72, .73, .75), Color(.80, .65, .30), Color(.80, .81, .83), Color(.10, .10, .11), Color(.22, .22, .24)
PARTS = {}


def part(f):
    PARTS[f.__name__] = f
    return f


def tag(s, name, color):
    s.label, s.color = name, color
    return s


def tr_thread(d, core_r, length, ends=('fade', 'fade')):
    t = TrapezoidalThread(diameter=d, pitch=p.SCREW['lead'], thread_angle=30, length=length, external=True, end_finishes=ends)
    return t, cyl(core_r, length)


@part
def lead_screw():
    """Tr8x2, one start, cut to length from a 100 mm screw, both ends chamfered"""
    L = p.Z_SCREW1 - p.Z_SCREW0
    t = TrapezoidalThread(diameter=8.0, pitch=2.0, thread_angle=30, length=L, external=True, end_finishes=('chamfer', 'chamfer'))
    core = chamfer(cyl(t.root_radius + 0.02, L).edges(), 0.8)
    s = core.fuse(*[Solid(q.wrapped) for q in t.solids()])
    s = s if not isinstance(s, (list, tuple)) else s[0]
    return [tag(s, 'Lead screw Tr8x2', STEEL)]


@part
def flange_nut():
    """brass nut, 22 mm flange, 4 x 3.5 on 16 mm; origin on the flange face that sits on the ledge, long side toward -Z"""
    n = p.NUT
    b = cyl(n['body_d'] / 2, n['long'] + n['fl_t'] + n['short'], -n['long']) + cyl(n['fl_d'] / 2, n['fl_t'])
    for k in range(4):
        b -= Rot(0, 0, 45 + 90 * k) * Pos(n['pcd'] / 2, 0, -1) * Cylinder(n['hole'] / 2, 10, align=CC)
    L = n['long'] + n['fl_t'] + n['short']
    bore = cyl(3.1, L + 2, -n['long'] - 1)
    b -= bore
    t = TrapezoidalThread(diameter=8.3, pitch=2.0, thread_angle=30, length=L + 4, external=True, end_finishes=('raw', 'raw'))
    tool = Pos(0, 0, -n['long'] - 2) * Compound(children=[Solid(q.wrapped) for q in t.solids()])
    b = b - tool
    b = chamfer(b.edges().filter_by(lambda e: e.geom_type.name == 'CIRCLE' and abs(e.radius - n['body_d'] / 2) < .01 and e.center().Z < -5), 0.6)
    return [tag(b, 'Tr8x2 flange nut', BRASS)]


@part
def coupler():
    """5 to 8 mm beam coupler, 19 x 25, one helical cut, two M4 set screws per end; centre at the origin, 5 mm bore down"""
    D, L = p.COUPLER['D'], p.COUPLER['L']
    b = Pos(0, 0, -L / 2) * Cylinder(D / 2, L, align=CC)
    b = chamfer(b.edges(), 0.5)
    b -= Pos(0, 0, -L / 2 - 1) * Cylinder(2.5, L / 2 + 0.3, align=CC)
    b -= Pos(0, 0, -0.8) * Cylinder(4.0, L, align=CC)
    turns, pitch, w = 3.25, 2.1, 0.8
    h = Helix(pitch=pitch, height=turns * pitch, radius=6.6)
    e = Edge(h.wrapped)
    prof = Plane(origin=e @ 0, z_dir=e % 0, x_dir=Vector((e @ 0).X, (e @ 0).Y, 0)) * Rectangle(7.2, w)
    cut = sweep(prof, path=e, is_frenet=True)
    b -= Pos(0, 0, -turns * pitch / 2) * cut
    out, z1 = [], L / 2 - 3.6
    for z in (z1, -z1):
        for a in (0, 90):
            hole = Pos(0, 0, z) * Rot(0, 0, a) * Rot(0, 90, 0) * Cylinder(2.0, 12, align=CC)
            b -= hole
            r0 = 4.0 if z > 0 else 2.5
            g = Pos(0, 0, z) * Rot(0, 0, a) * Rot(0, 90, 0) * (Pos(0, 0, r0) * (Cylinder(1.98, 4.0, align=CC) - Pos(0, 0, 2.0) * extrude(RegularPolygon(1.155, 6), 3)))
            out.append(tag(g, 'M4 set screw', DARK))
    return [tag(b, 'Beam coupler 5 to 8', ALU)] + out


@part
def motor():
    """NEMA 17, 40 mm body (DFRobot FIT0278 drawing): 42.3 square, 22 x 2 pilot, 5 mm D shaft 23 long, M3 x 4.5 deep on 31 mm.
    Origin on the mounting face, shaft toward +Z, connector toward -Y"""
    m = p.MOTOR
    a, L = m['face'], 40.5
    sq = lambda r, z, h, s=a: Pos(0, 0, z) * extrude(RectangleRounded(s, s, r), h)
    front = sq(4.2, -8.0, 8.0)
    rear = sq(4.2, -L, 9.0)
    mid = Pos(0, 0, -L + 9.0) * extrude(chamfer(Rectangle(a - 0.3, a - 0.3).vertices(), 5.2), L - 17.0)
    mid -= Pos(0, 0, -L) * Cylinder(3.0, L, align=CC)
    pilot = cyl(m['boss_d'] / 2, m['boss_h'])
    holes = [(sx * 15.5, sy * 15.5) for sx in (1, -1) for sy in (1, -1)]
    out = []
    for x, y in holes:
        front -= Pos(x, y, -m['tap']) * Cylinder(1.5, 6, align=CC)
        rear -= Pos(x, y, -L - 1) * Cylinder(2.9, 3.2, align=CC)
        s = Pos(x, y, -L + 0.4) * (Cylinder(2.7, 1.8, align=CC) - Pos(0, 0, -0.1) * Box(3.6, 0.7, 1.0, align=CC) - Pos(0, 0, -0.1) * Box(0.7, 3.6, 1.0, align=CC))
        out.append(tag(s, 'Case screw', STEEL))
    front = front + pilot - Pos(0, 0, -9) * Cylinder(4.6, 12, align=CC)
    rear -= Pos(0, 0, -L - 1) * Cylinder(4.6, 11, align=CC)
    rear -= box(-9.2, -a / 2 - 1, -L + 0.8, 9.2, -a / 2 + 5.5, -L + 7.0)
    conn = box(-8.0, -a / 2 - 1.6, -L + 1.2, 8.0, -a / 2 + 5.0, -L + 6.0) - box(-7.0, -a / 2 - 2, -L + 1.9, 7.0, -a / 2 + 3.6, -L + 5.3)
    conn -= [box(-5.3 + 2 * k, -a / 2 - 0.4, -L + 3.3, -4.7 + 2 * k, -a / 2 + 4, -L + 3.9) for k in range(6)]
    pins = [box(-5.3 + 2 * k, -a / 2 - 0.4, -L + 3.3, -4.7 + 2 * k, -a / 2 + 4, -L + 3.9) for k in range(6)]
    shaft = cyl(m['shaft_d'] / 2, m['shaft_l'] + L - 2, -L + 2)
    shaft -= box(2.0, -4, 5.0, 4, 4, m['shaft_l'] + 1)
    shaft = chamfer(shaft.edges().filter_by(lambda e: e.center().Z > m['shaft_l'] - .01).filter_by(lambda e: e.geom_type.name == 'CIRCLE'), 0.4)
    ring = lambda z: tag(Pos(0, 0, z) * (Cylinder(4.55, 2.5, align=CC) - Pos(0, 0, -1) * Cylinder(2.5, 5, align=CC)), 'Motor bearing', STEEL)
    return [tag(front, 'Front cap', ALU), tag(mid, 'Stator', BLACK), tag(rear, 'Rear cap', ALU), tag(shaft, 'Shaft', STEEL), tag(conn, 'Connector', Color(.93, .92, .86)),
            ring(-0.6), ring(-L + 1.2)] + [tag(q, 'Pin', BRASS) for q in pins] + out


@part
def magnet():
    d, h = p.MAGNET['d'], p.MAGNET['h']
    b = chamfer(cyl(d / 2, h).edges(), 0.2)
    n = b & box(0, -5, -1, 5, 5, 5)
    s = b & box(-5, -5, -1, 0, 5, 5)
    return [tag(n, 'Magnet north half', Color(.75, .16, .14)), tag(s, 'Magnet south half', Color(.62, .64, .67))]


@part
def hub_thread_tool():
    """cutter for the printed Tr8x2 thread in the magnet hub: a snug fit on the screw, saved in its final place"""
    import layout as L
    z0, z1 = p.Z_HUB0 - 1.0, p.Z_SCREW1 + 0.2
    zt = z0 - 2.0
    n = z1 - zt + 2.0
    t = TrapezoidalThread(diameter=8.4, pitch=2.0, thread_angle=30, length=n, external=True, end_finishes=('raw', 'raw'))
    s = cyl(3.12, n).fuse(*[Solid(q.wrapped) for q in t.solids()])
    s = s if not isinstance(s, (list, tuple)) else s[0]
    s = Pos(0, 0, zt) * Rot(0, 0, L.SCREW_TURN + 360.0 * (zt - p.Z_SCREW0) / 2.0) * s
    s = s & cyl(6, z1 - z0, z0)
    return [tag(s, 'Tr8x2 cutter', STEEL)]


# ---------------------------------------------------------------- fasteners and bearings (own models, free to share)
def _shcs(d, L, dk, k, s, t, thread_l, name, color=BLACK):
    """socket head cap screw: origin at the seat under the head, tip toward +Z; thread drawn at its root size with a cosmetic step"""
    b = cyl(d / 2, L) + cyl(dk / 2, k, -k)
    b -= Pos(0, 0, -k - 0.01) * extrude(RegularPolygon(s / math.sqrt(3), 6), t)
    b = chamfer(b.edges().filter_by(lambda e: e.geom_type.name == 'CIRCLE' and abs(e.center().Z + k) < .01), 0.35)
    b = chamfer(b.edges().filter_by(lambda e: e.geom_type.name == 'CIRCLE' and abs(e.center().Z - L) < .01), 0.5)
    pitch = {2: 0.4, 3: 0.5, 5: 0.8, 6: 1.0}[d]
    n = int((thread_l - 0.8) / pitch)
    prof = []
    for i in range(n):                                  # ring grooves, light and close to the real look
        z = L - 0.7 - i * pitch
        prof.append(Polyline([(d / 2 + .01, z), (d / 2 - 0.54 * pitch, z - pitch / 2), (d / 2 + .01, z - pitch), (d / 2 + .01, z)]))
    for q in prof:
        f = make_face(Plane.XZ * q)
        b -= revolve(f, Axis.Z)
    return [tag(b, name, color)]


@part
def m5x45():
    return _shcs(5, 45, 8.5, 5, 4, 2.5, 22, 'M5 x 45 socket head')


@part
def m5x16():
    return _shcs(5, 16, 8.5, 5, 4, 2.5, 15, 'M5 x 16 socket head')


@part
def m3x8():
    return _shcs(3, 8, 5.5, 3, 2.5, 1.3, 7.5, 'M3 x 8 socket head')


@part
def m6x12_low():
    return _shcs(6, 12, 10, 4, 4, 2.0, 11, 'M6 x 12 low head')


@part
def m2x6():
    b = cyl(0.95, 6) + (Pos(0, 0, -1.6) * Cylinder(1.9, 1.6, align=CC))
    b -= Pos(0, 0, -1.7) * Box(2.2, 0.5, 1.1, align=CC)
    b -= Pos(0, 0, -1.7) * Box(0.5, 2.2, 1.1, align=CC)
    b = chamfer(b.edges().filter_by(lambda e: e.geom_type.name == 'CIRCLE' and abs(e.center().Z - 6) < .01), 0.5)
    return [tag(b, 'M2 x 6 thread-forming', STEEL)]


@part
def m5_nyloc():
    """origin on the flat face, nylon end toward +Z"""
    h = extrude(RegularPolygon(8 / math.sqrt(3), 6), 3.9) & cyl(4.55, 3.9)
    b = h + cyl(4.0, 5.0 - 0.01) - cyl(2.1, 7, -1) - cyl(2.9, 1.0, 3.75)
    ring = cyl(2.9, 1.0, 3.75) - cyl(2.0, 3, 3)
    return [tag(b, 'M5 locknut', STEEL), tag(ring, 'Nylon ring', Color(.20, .38, .75))]


@part
def m5_washer():
    return [tag(cyl(5, 1.0) - cyl(2.65, 3, -1), 'M5 washer', STEEL)]


def _insert(d, D, L, name):
    b = cyl(D / 2 - 0.22, L) + cyl(D / 2, L * 0.36, 0.35) + cyl(D / 2, L * 0.24, L * 0.52) - cyl(d / 2 * 0.93, L + 2, -1)
    return [tag(b, name, BRASS)]


@part
def m3_insert():
    """origin on the flush face, into the hole toward +Z"""
    return _insert(3, 4.7, 4.3, 'M3 insert')


@part
def m5_insert():
    return _insert(5, 7.11, 7.87, 'M5 insert')


@part
def dowel6x12():
    b = Pos(0, 0, -6) * Cylinder(3, 12, align=CC)
    return [tag(chamfer(b.edges(), 0.6), 'Dowel 6 x 12', STEEL)]


def _bearing(d, D, B, di, Do, nb, rb, name):
    """shielded ball bearing: centre at the origin"""
    def tube(ro, ri, h, z=0):
        return Pos(0, 0, z - h / 2) * (Cylinder(ro, h, align=CC) - Pos(0, 0, -1) * Cylinder(ri, h + 2, align=CC))
    rm = (di + Do) / 4
    inner, outer = tube(di / 2, d / 2, B), tube(D / 2, Do / 2, B)
    groove = revolve(Plane.XZ * Pos(rm, 0) * Circle(rb + 0.05), Axis.Z)
    inner, outer = inner - groove, outer - groove
    inner = chamfer(inner.edges().filter_by(lambda e: abs(rad(e) - d / 2) < .01), 0.25)
    outer = chamfer(outer.edges().filter_by(lambda e: abs(rad(e) - D / 2) < .01), 0.3)
    sh = [tube(Do / 2, di / 2 + 0.15, 0.25, s * (B / 2 - 0.35)) for s in (1, -1)]
    balls = [Pos(rm * math.cos(2 * math.pi * k / nb), rm * math.sin(2 * math.pi * k / nb), 0) * Sphere(rb) for k in range(nb)]
    return [tag(inner, name + ' inner ring', STEEL), tag(outer, name + ' outer ring', STEEL)] + [tag(q, 'Shield', ALU) for q in sh] + [tag(q, 'Ball', STEEL) for q in balls]


@part
def b625():
    return _bearing(5, 16, 5, 7.4, 13.6, 8, 1.55, '625-2Z')


@part
def b608():
    return _bearing(8, 22, 7, 12.0, 19.0, 7, 1.98, '608-2Z')


@part
def collar():
    """8 x 16 x 8 set screw collar, centre at the origin, set screw toward +X"""
    b = Pos(0, 0, -4) * Cylinder(8, 8, align=CC)
    b = chamfer(b.edges(), 0.5) - Pos(0, 0, -5) * Cylinder(4, 10, align=CC)
    b -= Rot(0, 90, 0) * Cylinder(2.0, 12, align=CC)
    g = Rot(0, 90, 0) * (Pos(0, 0, 3.9) * (Cylinder(1.98, 4.4, align=CC) - Pos(0, 0, 2.2) * extrude(RegularPolygon(1.155, 6), 3)))
    return [tag(b, 'Shaft collar 8 mm', STEEL), tag(g, 'M4 set screw', BLACK)]


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'step'), exist_ok=True)
    for n in (sys.argv[1:] or PARTS):
        c = Compound(label=n, children=PARTS[n]())
        bb = c.bounding_box()
        ok = all(s.is_valid for s in c.solids())
        export_step(c, os.path.join(HERE, 'step', n + '.step'))
        print(f'{n:16s} solids {len(c.solids()):2d}  valid {ok}  vol {c.volume:8.1f} mm3  box', [round(v, 2) for v in (*bb.min, *bb.max)], flush=True)
