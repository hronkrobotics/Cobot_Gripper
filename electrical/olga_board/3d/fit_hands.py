"""Does the real board fit into the hands? Every part of the 3D model, with plugs, wires and a USB cable, against every part of the CAD.

    python fit_hands.py link|rail|iris [least gap, default 0.5]

mechanical/cadkit/asm.py treats the board as one part and forgives overlaps with the shells, because of the crush ribs. This script looks at each board part alone.
1. in place, at many openings: overlaps and gaps below the limit, with the place in the frame of the board (../design/board.py: middle of the outline, upper face = 0)
2. the way in: OLGA Link from the rear without plugs, OLGA Rail and OLGA Iris from below with the plugs in, against all parts that are already there at that build step
Reads mechanical/ and writes nothing.
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
HAND, NEAR = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else .5
sys.argv = sys.argv[:1]
sys.path.insert(0, HERE)
import make_3d as X                                          # noqa: E402
sys.path.insert(0, os.path.join(X.REPO, "mechanical", "cadkit"))
import asm                                                   # noqa: E402
import manifold3d as m3                                      # noqa: E402
import numpy as np                                           # noqa: E402
import trimesh                                               # noqa: E402
from frames import matrix4                                   # noqa: E402
from scipy.spatial import cKDTree                            # noqa: E402

OPEN = {"link": [-2.5, *range(0, 141, 5), 141, 142, 143, 144, 145], "rail": [-3, *range(0, 141, 10)], "iris": [3, *range(10, 151, 10)]}[HAND]
WAY = {"link": (0, -1, 0), "rail": (0, 0, -1), "iris": (0, 0, -1)}[HAND]
SHUT = max(0, OPEN[0])                                       # opening for the two looks at one place only
A = asm.Asm(HAND)
AT = np.array([c[2][0] for c in A.T.CH if c[1] == "Board"][0])
BUILD = [c[3] for c in A.T.CH if c[1] == "Board"][0]


def board_parts():
    out = []
    parts = X.build(True)                                    # every part at its largest size
    num = X.numbers(X.build(), parts)
    parts = X.build(True)
    for r, v in parts.items():
        out += [(r, b.name, X.mesh(b.solid)) for b in v]
    for r, e in num["plugs"].items():
        if e["plug"]:
            out.append(("plug in " + r, e["plug"], X.mesh(X.plug_at(r))))
            q = e["with_plug"]
            if HAND == "link":                               # there the plugs go in after the board. On the other hands they are in before
                out.append(("lift of " + r, "plug %.0f mm higher" % X.PULL, X.mesh(X.K.box(q[0], q[3], q[1], q[4], 7.1, q[5] + X.PULL))))
        q = e["cable_room"]
        out.append(("wires of " + r, "room up to %.0f" % q[5], X.mesh(X.K.box(q[0], q[3], q[1], q[4], q[2], q[5]))))
    q = X.usb_plug(num["usb"])
    out.append(("USB cable plug", "body", X.mesh(X.K.box(q[0], q[3], q[1], q[4], q[2], q[5]))))
    return out


def cloud(m, box):
    """points on the surface inside a box, about 0.15 mm apart"""
    q = m ^ m3.Manifold.cube(box[1] - box[0], False).translate(box[0])
    if q.is_empty():
        return np.zeros((0, 3))
    g = q.to_mesh()
    t = trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts), process=False)
    p, _ = trimesh.sample.sample_surface(t, int(min(90000, 60 * t.area + 2000)), seed=1)
    return np.vstack([p, t.vertices])


def place(a, h):
    b = np.array(a.bounding_box()).reshape(2, 3)
    p, q = cloud(a, (b[0] - .01, b[1] + .01)), cloud(h, (b[0] - NEAR - .2, b[1] + NEAR + .2))
    if not len(q):
        return "?"
    d, i = cKDTree(q).query(p)
    k = d.argmin()
    return "x %.1f y %.1f z %.1f" % tuple((p[k] + q[i[k]]) / 2)


def hand(opening):
    for _, grp, part, f, step in A.place(opening):
        if part != "Board":
            m = np.array(matrix4(f))
            m[:3, 3] -= AT
            yield part, step, m[:3]


def edges(parts):
    """air beside the board in the middle of its thickness. Its two faces lie on ledges, ribs and posts on purpose, so the pair "PCB" says nothing about the edges"""
    from shapely.geometry import LineString, Point, Polygon
    from shapely.ops import nearest_points
    c = {"left": ((-35, -24), (-35, 24)), "right": ((35, -24), (35, 24)), "lower": ((-34, -25), (34, -25)), "upper": ((-34, 25), (34, 25))}
    c = {k: LineString(v) for k, v in c.items()} | {"corner %+d %+d" % (x, y): Point(x, y) for x in (-35, 35) for y in (-25, 25)}
    best = {}
    for part, h in parts.items():
        ring = [Polygon(q) for q in h.slice(-X.T / 2).to_polygons() if len(q) > 2]
        for k, g in c.items():
            for q in ring:
                d = q.exterior.distance(g)
                if d < best.get(k, (9,))[0]:
                    p = nearest_points(q.exterior, g)[0]
                    best[k] = (d, part, p.x, p.y)
    print("air beside the board, at half its thickness: " + "; ".join("%s %.2f (%s at x %.1f y %.1f)" % (k, *v) for k, v in best.items()))


def main():
    board = board_parts()
    raw, first = {}, True
    bb = np.array([b[2].bounding_box() for b in board])
    found = {}
    for o in OPEN:
        for part, step, f in hand(o):
            if part not in raw:
                raw[part] = A.closed(*A.mesh(part)) or m3.Manifold.hull_points(A.mesh(part)[0].astype(np.float32))
            h = raw[part].transform(f)
            q = np.array(h.bounding_box())
            for i in np.nonzero(((bb[:, :3] - NEAR < q[3:]) & (bb[:, 3:] + NEAR > q[:3])).all(1))[0]:
                r, n, m = board[i]
                c = m ^ h
                v = c.volume()
                g = 0.0 if v > 1e-3 else m.min_gap(h, NEAR + .01)
                if g < NEAR and (v, -g) > (lambda e: (e[0], -e[1]))(found.get((r, part), (0, 9))):
                    e = np.array(c.bounding_box()).reshape(2, 3) if v > 1e-3 else None
                    found[r, part] = (v, g, o, "x %.1f y %.1f z %.1f" % tuple(e.mean(0)) + ", %.2f x %.2f x %.2f" % tuple(e[1] - e[0]) if v > 1e-3 else place(m, h), n)
    print("%s, %d openings from %s to %s, board parts at their largest size, limit %.2f mm. Frame of the board" % (HAND, len(OPEN), OPEN[0], OPEN[-1], NEAR))
    for (r, part), (v, g, o, where, n) in sorted(found.items(), key=lambda q: (-q[1][0], q[1][1])):
        print("  %-8s %-15s %-22s %-22s at opening %s: %s" % ("OVERLAP" if v else "gap %.2f" % g, r, n[:22], part, o, where + (", %.2f mm3" % v if v else "")))
    edges({p + "#%d" % i: raw[p].transform(f) for i, (p, s, f) in enumerate(hand(SHUT)) if not p.startswith("m2x6")})
    # the way in
    with_plugs = HAND != "link"
    movers = [b for b in board if not b[0].startswith(("wires", "USB cable", "lift")) and (with_plugs or not b[0].startswith("plug"))]
    there = {p + "#%d" % i: raw[p].transform(f) for i, (p, s, f) in enumerate(hand(SHUT)) if s < BUILD}
    worst = {}
    for s in np.arange(0, 80.1, .5):
        for r, n, m in movers:
            k = m.translate(tuple(np.array(WAY) * s))
            b = np.array(k.bounding_box())
            for p, h in there.items():
                q = np.array(h.bounding_box())
                if (b[:3] < q[3:]).all() and (b[3:] > q[:3]).all():
                    c = k ^ h
                    v = c.volume()
                    if v > 1e-3 and v > worst.get((r, p.split("#")[0]), (0,))[0]:
                        worst[r, p.split("#")[0]] = (v, s, np.array(c.bounding_box()).round(2).tolist())
    print("way in, along %s, %s plugs, parts of build steps before %d: %s" % (WAY, "with" if with_plugs else "without", BUILD, "free" if not worst else ""))
    for (r, p), (v, s, b) in sorted(worst.items(), key=lambda q: -q[1][0]):
        print("  hits: %-10s %-18s %.2f mm3 when %.1f mm out, box %s" % (r, p, v, s, b))


if __name__ == "__main__":
    main()
