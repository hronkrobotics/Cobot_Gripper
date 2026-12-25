"""Extra bought parts for the shared modules. Writes step/<name>.step.  python bought_extra.py [names]
    pinion_m1_24_b12   JLCMC CCLD-C2E1-CJ-1.0-24-B10-A-P12: module 1, 24 teeth, 10 wide, bore 12 H7. Origin as in bought_motion: axis Z, face z = 0, tooth space on +X
    rack_m1_82         JLCMC CALB-C2-JP-1.0-ZC-L82-A6-B35-C34: 82 long, 10 x 12, side threads M3 at 6, 41, 75 mm from one end. Origin on the pitch line in the middle:
                       threads at x = -35, 0, +34 in the +Y face, 5.5 below the pitch line, tooth at x = 0 (where the teeth sit against the threads is NOT known from the maker)
    motor_lead_<du>_<dv>_<angle>   plug with its four wires, bent into the electronics box. BOX frame. Written by core_place.core() when it is missing
    robot_cable        end of the robot cable (Same Sky CDM818, 5.3 mm) in the clamp, wires into the box. BOX frame
    controller_board   the bare board, and controller_board_parts with everything on it, drawn from electrical/design (shared board when it exists, else rev A). Run it again after the board changed
    m8x12_low, dowel_8x16, m2x20_cap, m2_nut   from the tables of bought_fasteners.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)


def _motion(name, solids):
    import bought_motion as bm
    bm.save(name, solids)


def pinion_m1_24_b12():
    import bought_motion as bm
    _motion('pinion_m1_24_b12', bm.pinion(1.0, 24, 10.0, 12.0, name='Pinion CCLD-C2E1-CJ-1.0-24-B10-A-P12'))


def rack_m1_82():
    import bought_motion as bm
    _motion('rack_m1_82', bm.rack(1.0, 82.0, 10.0, 12.0, 11.0, side_holes=[(-35.0, -5.5), (0.0, -5.5), (34.0, -5.5)], hole=(2.5, 6.0, 3.0), name='Rack CALB-C2-JP-1.0-ZC-L82-A6-B35-C34'))


# ------------------------------------------------------------------ cables, drawn in the box frame (u, v, w)
SLEEVE = 5.0                                       # shrink sleeve on the solder cups of the plug


def _sweep(points, tangents, d):
    """round wire along a smooth curve through the points"""
    from build123d import Circle, Edge, Plane, Vector, Wire, sweep
    e = Edge.make_spline([Vector(*q) for q in points], tangents=[Vector(*t) for t in tangents])
    s = sweep((Plane(origin=e @ 0, z_dir=e % 0).location * Circle(d / 2)).face(), path=Wire([e]))
    q = s.solids()
    if len(q) != 1:
        raise RuntimeError('wire sweep gave %d solids' % len(q))
    return q[0]


def motor_lead(name, plug):
    """plug = frame (o, x, y, z) of the plug in the box frame"""
    import bought_drive as bd
    import core_parts_numbers as N
    from build123d import Plane
    from frames import apply
    at = Plane(origin=plug[0], x_dir=plug[1], z_dir=plug[3]).location
    out = [bd.tag(at * q, q.label, q.color) for q in bd.ak45_plug(sleeve=SLEEVE, tail=0.0)]
    a, b, c = bd.PIN_X
    side = 1 if plug[1][1] > 0 else -1
    z = bd.PLUG['back'] + SLEEVE
    for x, y, d, col, n in ((a, 0, 3.0, bd.BLACK, 'Motor wire, minus'), (b, 0, 3.0, bd.RED, 'Motor wire, plus'), (c, .75, 1.2, bd.WHITE, 'CAN wire'), (c, -.75, 1.2, bd.BLUE, 'CAN wire')):
        p0 = apply(plug, (x, y * (1 / .75 if abs(y) else 1), z))
        g = (-N.BU - 1.6, side * x, N.LEAD_W + (y if side > 0 else y))
        i = (-N.BU + N.WALL + 1.6, g[1], g[2])
        end = (i[0] + 3.5, g[1], g[2] - 1.0)                              # goes on to the motor connector of the board
        t = plug[3]
        L = ((p0[0] - g[0]) ** 2 + (p0[1] - g[1]) ** 2 + (p0[2] - g[2]) ** 2) ** .5
        out.append(bd.tag(_sweep([p0, g], [tuple(1.15 * L * q for q in t), (1.15 * L, 0, 0)], d), n, col))
        out.append(bd.tag(_sweep([g, i, end], [(1, 0, 0), (.9, 0, -.44)], d), n, col))
    _motion(name, out)


def robot_cable():
    import bought_drive as bd
    import core_parts_numbers as N
    from build123d import Color, Cylinder, Plane
    v, w, r = N.CABLE_V, N.CABLE_W, N.CABLE_R
    u1 = N.WIRE_WIN[0] - 2.5
    out = [bd.tag(_sweep([(-62.0, v, w), (u1, v, w)], [(1, 0, 0), (1, 0, 0)], 2 * r), 'Robot cable, 5.3 mm', bd.BLACK)]
    um = sum(N.WIRE_WIN) / 2
    for k, (col, n) in enumerate(((GREY_, '24 V, grey'), (RED_, 'GND, red'), (WHITE_, 'A, white'), (BROWN_, 'B, brown'))):
        dy, dz = (-.75, .75)[k % 2], (-.75, .75)[k // 2]
        q = um + 2.4 * (k - 1.5)
        out.append(bd.tag(_sweep([(u1 - .1, v + dy, w + dz), (q, -N.BV + 1.2, N.TOP + 1.7), (q + .3, -N.BV + 3.4, N.TOP + 2.4)], [(1, 0, 0), (0, 1, .4)], 1.2), n, Color(*col)))
    _motion('robot_cable', out)


GREY_, RED_, WHITE_, BROWN_ = (.5, .5, .52), (.75, .12, .1), (.92, .92, .9), (.4, .25, .15)


# ------------------------------------------------------------------ controller board, drawn from the data of the electronics team
def _load(name, folder, alias=None):
    import importlib.util
    spec = importlib.util.spec_from_file_location(alias or name, os.path.join(folder, name + '.py'))
    m = importlib.util.module_from_spec(spec)
    sys.modules[alias or name] = m
    spec.loader.exec_module(m)
    return m


def controller_board(print_places=False):
    """board model from electrical/design: shared_board.py + shared_shapes.py when they exist, else board.py + shapes.py (rev A).
    Outline, holes, places, body rectangles and heights come from there; caps, pins and colours are drawn to look like the part.
    Frame: middle of the board, x = u, y = v, z = 0 on the component side"""
    import math
    from build123d import Box, Color, Cylinder, Pos, Rot
    import bought_motion as bm
    d = os.path.normpath(os.path.join(HERE, '..', '..', 'electrical', 'design'))
    pick = lambda *n: next(q for q in n if os.path.exists(os.path.join(d, q + '.py')))
    sys.path.insert(0, d)
    B, SH = _load(pick('shared_board', 'board'), d), _load(pick('shared_shapes', 'shapes'), d)
    sys.path.remove(d)
    L, W = B.BOARD
    t = getattr(B, 'THICK', 1.6)
    BLACK, WHITE, SILVER, BROWN, BLUE, RED, GREEN, GOLD, GREY = [Color(*c) for c in ((.09, .09, .1), (.93, .92, .87), (.78, .79, .81), (.55, .35, .2), (.1, .25, .6), (.75, .1, .08), (.04, .32, .18), (.85, .68, .3), (.35, .36, .38))]

    def bx(x0, y0, z0, x1, y1, z1):
        return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))

    def cy(x, y, r, z0, z1):
        return Pos(x, y, (z0 + z1) / 2) * Cylinder(r, z1 - z0)

    xy = lambda h: (B.X0 + B.P * B.COLS.index(h[0].upper()) - L / 2, B.Y0 + B.P * (int(h[1:]) - 1) - W / 2)
    pcb = bx(-L / 2, -W / 2, -t, L / 2, W / 2, 0)
    for x, y in B.HOLES:
        pcb -= cy(x - L / 2, y - W / 2, B.HOLE_D / 2, -3, 1)
    out, tall = [bm.tag(pcb.solids()[0], 'Board', GREEN)], []
    for ref, p in B.PARTS.items():
        k = SH.package(p['package'])
        ox, oy = xy(p['at'])
        at = Pos(ox, oy, 0) * Rot(0, 0, 90 * p.get('rot', 0))
        nm, h, q = p['package'], k['height'], k['body']
        add = lambda s, c, n='': out.extend(bm.tag(at * z, (ref + ' ' + n).strip(), c) for z in s.solids())
        big = max(q, key=lambda r: (r[2] - r[0]) * (r[3] - r[1])) if q else None
        for _, x, y in k['pins']:
            add(cy(x * B.P, y * B.P, .3, -t - 1.4, .4), SILVER, 'leg')
        if 'XIAO' in nm:
            m = k['module']
            for r in q:
                add(bx(r[0], r[1], 0, r[2], r[3], 8.5), BLACK, 'socket')
                add(bx(r[0], r[1], 8.5, r[2], r[3], 11.0), BLACK, 'pin strip')
            add(bx(m[0][0], m[0][1], 11.0, m[0][2], m[0][3], 12.2), GREY, 'XIAO')
            yc = (m[1][1] + m[1][3]) / 2
            add(bx(m[1][2] - 7.4, yc - 4.47, 12.3, m[1][2], yc + 4.47, 15.5) - bx(m[1][2] - 5, yc - 3.9, 12.9, m[1][2] + 1, yc + 3.9, 14.9), SILVER, 'USB-C socket')
            c = (m[0][0] + 6.5, yc)
            add(bx(c[0] - 5, c[1] - 6, 12.2, c[0] + 5, c[1] + 6, 14.4), SILVER, 'radio shield')
            hh = 15.5
        elif 'module' in k:
            m = k['module'][0]
            for r in q:
                add(bx(r[0], r[1], 0, r[2], r[3], 8.5), BLACK, 'socket')
            add(bx(m[0], m[1], 11.0, m[2], m[3], 12.6), RED, 'module')
            c = ((m[0] + m[2]) / 2, (m[1] + m[3]) / 2)
            add(bx(c[0] - 4, c[1] - 4, 12.6, c[0] + 4, c[1] + 4, h), SILVER, 'heat sink')
            hh = h
        elif nm.startswith('CP_Radial'):
            x0, x1 = min(r[0] for r in q), max(r[2] for r in q)
            y0, y1 = min(r[1] for r in q), max(r[3] for r in q)
            add(cy((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, .4, h), BLUE, 'capacitor')
            hh = h
        elif nm.startswith(('R_', 'D_')) and h < 6:
            r = max(q, key=lambda r: r[3] - r[1])
            c, y = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
            dia, ln = r[3] - r[1], r[2] - r[0]
            add(Pos(c, y, dia / 2 + .1) * Rot(0, 90, 0) * Cylinder(dia / 2, ln), BROWN if nm[0] == 'R' else BLACK, 'body')
            xs = [x * B.P for _, x, _ in k['pins']]
            for a, b in ((min(xs), r[0]), (r[2], max(xs))):
                if b - a > .3:
                    add(Pos((a + b) / 2, y, dia / 2 + .1) * Rot(0, 90, 0) * Cylinder(.3, b - a), SILVER, 'wire')
            hh = h
        elif 'JST' in nm or 'XH' in nm.split('_')[0]:
            r = big
            add(bx(r[0], r[1], 0, r[2], r[3], 7.0) - bx(r[0] + 1, r[1] + 1, 1.5, r[2] - 1, r[3] - 1, 8), WHITE, 'header')
            for _, x, y in k['pins']:
                add(bx(x * B.P - .32, y * B.P - .32, 1.4, x * B.P + .32, y * B.P + .32, 5.8), SILVER, 'pin')
            add(bx(r[0] + 1.1, r[1] + 1.1, 2, r[2] - 1.1, r[3] - 1.1, h), WHITE, 'plug')
            hh = h
        elif 'PinHeader' in nm:
            r = big
            add(bx(r[0], r[1], 0, r[2], r[3], 2.5), BLACK, 'pins')
            add(bx(r[0] + .1, r[1] + .1, 2.6, r[2] - .1, r[3] - .1, h), BLACK, 'shunt')
            hh = h
        else:
            for r in q:
                col = RED if ref[0] == 'F' else BLACK
                add(bx(r[0], r[1], .1, r[2], r[3], h), GOLD if 'PTC' in nm else BROWN if nm[0] == 'C' else col, 'body')
            hh = h
        tall.append((round(hh, 1), ref, nm, [round(v, 1) for v in tuple((at * Pos(*[(big[0] + big[2]) / 2, (big[1] + big[3]) / 2, 0])).position)[:2]] if big else None))
        if print_places:
            print(ref, nm, 'height', hh, 'middle (u, v)', tall[-1][3])
    _motion('controller_board', out[:1])
    _motion('controller_board_parts', out[1:])
    return sorted(tall, reverse=True)


def _fast(name):
    def go():
        import bought_fasteners as bf
        bf.write(name)
    return go


PARTS = {'pinion_m1_24_b12': pinion_m1_24_b12, 'rack_m1_82': rack_m1_82, 'robot_cable': robot_cable, 'controller_board': controller_board}
PARTS.update({n: _fast(n) for n in ('m8x12_low', 'dowel_8x16', 'm2x20_cap', 'm2_nut')})

if __name__ == '__main__':
    for n in sys.argv[1:] or PARTS:
        PARTS[n]()
