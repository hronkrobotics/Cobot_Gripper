"""Linear statics of parts with 10-node tetrahedra. Units: mm, N, MPa, g. Everything that comes out is a calculation, not a test.

    from fea import *
    m = Model('Motor plate, 2.5 N m')
    m.add('plate', 'rail/parts_drive.py:Motor Plate', '6061')
    for x, y in SCREWS:         # their places are listed by the command "faces" below
        m.fix(Ring('z', at=(x, y), on=70.5, r=(1.8, 3.0)), name='M3 head')
    m.remote(Cyl('z', at=(0, 0), r=19.2), point=(0, 0, 70.5), M=(0, 0, 2500), name='motor torque')
    r = m.run()                 # two meshes, the second one finer where it matters
    r.show(); r.save(); r.picture()

Command line:
    python fea.py faces "rail/parts_drive.py:Motor Plate"       every flat and round face, written as a selector
    python fea.py mesh  "rail/parts_drive.py:Motor Plate" [size]  mesh test: elements, time, volume error
See README.md for the limits of the method.
"""
import json
import os
import sys
import tempfile
import time

THREADS = int(os.environ.get('FEA_THREADS', '4'))                    # the computer is shared
for _k in ('MKL_NUM_THREADS', 'OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ.setdefault(_k, str(THREADS))
os.environ.setdefault('KMP_BLOCKTIME', '0')                          # waiting threads sleep, much faster when other programs use the processor too
if 'PYPARDISO_MKL_RT' not in os.environ:                             # saves pypardiso a search through the whole Python folder
    import glob as _glob
    _g = _glob.glob(os.path.join(sys.prefix, 'Library', 'bin', 'mkl_rt*.dll'))
    if _g:
        os.environ['PYPARDISO_MKL_RT'] = _g[0]
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import numpy as np                                                   # noqa: E402
import scipy.sparse as sp                                            # noqa: E402
from scipy.spatial import cKDTree                                    # noqa: E402
import geometry                                                      # noqa: E402
from materials import MAT, Material, von_mises                       # noqa: E402,F401
from select_faces import All, Box, Cyl, Plane, Rect, Ring, Sel, Tri, _others     # noqa: E402,F401

OUT = os.path.join(HERE, 'results')
G = 9.81

# ---------------------------------------------------------------- element: gmsh order, corners 0-3, middles 01 12 02 03 23 13
_a, _b = 0.5854101966249685, 0.1381966011250105
GP = np.full((4, 4), _b) + np.eye(4) * (_a - _b)                     # barycentric coordinates of the four Gauss points
EXTRA = np.linalg.inv(GP)                                            # Gauss point values -> corner values
EDGE = ((0, 1), (1, 2), (0, 2), (0, 3), (2, 3), (1, 3))
FACE = np.array([[0, 2, 1, 6, 5, 4], [0, 1, 3, 4, 9, 7], [0, 3, 2, 7, 8, 6], [1, 2, 3, 5, 8, 9]])      # corners then middles 01 12 20, seen from outside
_DL = np.array([[-1, -1, -1], [1, 0, 0], [0, 1, 0], [0, 0, 1]], float)


def shape10(L):
    L = np.atleast_2d(L)
    return np.column_stack([L[:, i] * (2 * L[:, i] - 1) for i in range(4)] + [4 * L[:, i] * L[:, j] for i, j in EDGE])


def dshape10(L):
    d = [(4 * L[i] - 1) * _DL[i] for i in range(4)] + [4 * (L[i] * _DL[j] + L[j] * _DL[i]) for i, j in EDGE]
    return np.array(d)


# seven point rule on a triangle, exact to degree 5
_s = np.sqrt(15)
_p, _q = (6 - _s) / 21, (6 + _s) / 21
TP = np.array([[1 / 3, 1 / 3], [_p, _p], [1 - 2 * _p, _p], [_p, 1 - 2 * _p], [_q, _q], [1 - 2 * _q, _q], [_q, 1 - 2 * _q]])
TW = np.array([9 / 40] + [(155 - _s) / 1200] * 3 + [(155 + _s) / 1200] * 3) / 2


def shape6(r, s):
    t = 1 - r - s
    return np.array([t * (2 * t - 1), r * (2 * r - 1), s * (2 * s - 1), 4 * t * r, 4 * r * s, 4 * s * t])


def dshape6(r, s):
    t = 1 - r - s
    return np.array([[1 - 4 * t, 1 - 4 * t], [4 * r - 1, 0], [0, 4 * s - 1], [4 * (t - r), -4 * r], [4 * s, 4 * r], [-4 * s, 4 * (t - s)]])


TN = np.array([shape6(*q) for q in TP])                              # (7, 6)
TD = np.array([dshape6(*q) for q in TP])                             # (7, 6, 2)


# ================================================================ mesh
class Mesh:
    """X nodes, T tets (10 nodes), B body of each tet, F surface triangles (6 nodes), FB their body, seam = pairs of nodes that lie on each other but are not joined"""


def make_mesh(bodies, sels, size, refine=(), curvature=12, smallest=None, view=None, threads=THREADS, bonds=None, verbose=False):
    """_make_mesh with a second and third try: surfaces that lie very close together can cut each other when the elements on round faces are too big"""
    best = None
    for k, (a, b, alg) in enumerate(((1, 1, 1), (1.04, 1, 1), (1, 1.5, 1), (1, 2.2, 1), (1, 2.2, 4))):
        try:
            m = _make_mesh(bodies, sels, size * a, refine, int(round(curvature * b)), smallest, view, threads, bonds, verbose, alg)
        except Exception as e:
            if (k == 4 and best is None) or isinstance(e, (ValueError, KeyError)):
                raise
            print(f'   mesh try {k + 1} failed ({str(e).splitlines()[0][:90]}), again with other settings')
            continue
        if not len(m.flat):
            return m
        if best is None or len(m.flat) < len(best.flat):
            best = m
        if k == 2:                                                    # flat elements come from the shape, more tries do not help
            break
    return best


def _make_mesh(bodies, sels, size, refine, curvature, smallest, view, threads, bonds, verbose, algorithm):
    """bodies = [(name, shape)], sels = every selector in use (Ring and Rect are cut into the surface),
    refine = [(selector, size) or ((x, y, z), radius, size)], view = (points, sizes) of an older mesh for an adapted one"""
    import gmsh
    from build123d import export_brep
    t0 = time.time()
    names = [b[0] for b in bodies]
    gmsh.initialize(interruptible=False)
    try:
        op = gmsh.option.setNumber
        op('General.Terminal', 1 if verbose else 0)
        op('General.NumThreads', threads)
        op('Geometry.ToleranceBoolean', 1e-3)                         # edges closer than this become one
        gmsh.model.add('m')
        occ = gmsh.model.occ
        vols, overlap = [], 0.0
        for i, (nm, sh) in enumerate(bodies):
            f = os.path.join(tempfile.gettempdir(), f'fea_{os.getpid()}_{i}.brep')
            export_brep(sh, f)
            dt = [q for q in occ.importShapes(f) if q[0] == 3]
            os.remove(f)
            if not dt:
                raise RuntimeError(f'{nm}: no closed solid')
            vols += [(q, i) for q in dt]
        tools = []
        for s in {repr(q): q for q in sels}.values():
            tools += [(2, t) for t in _cut_faces(occ, s)]
        owner = {}
        if len(vols) > 1 or tools:
            _, mp = occ.fragment([v[0] for v in vols], tools)
            occ.synchronize()
            for (v, i), got in zip(vols, mp):
                for q in got:
                    if q[0] == 3:
                        if q[1] in owner and owner[q[1]] != i:
                            overlap += occ.getMass(3, q[1])
                        owner.setdefault(q[1], i)
            loose = [s for s in gmsh.model.getEntities(2) if not len(gmsh.model.getAdjacencies(2, s[1])[0])]
            if loose:
                occ.remove(loose, recursive=True)
        else:
            owner = {v[0][1]: v[1] for v in vols}
        occ.synchronize()
        cad = [0.0] * len(bodies)
        for v, i in owner.items():
            cad[i] += occ.getMass(3, v)
        lo = np.array(gmsh.model.getBoundingBox(-1, -1)).reshape(2, 3)
        diag = float(np.linalg.norm(lo[1] - lo[0]))
        op('Mesh.MeshSizeMax', size)
        op('Mesh.MeshSizeMin', smallest or size / 12)
        op('Mesh.MeshSizeFromCurvature', curvature)
        op('Mesh.MeshSizeFromPoints', 0)
        op('Mesh.MeshSizeExtendFromBoundary', 1)
        op('Mesh.Algorithm', 6)
        op('Mesh.Algorithm3D', algorithm)
        op('Mesh.Optimize', 1)
        op('Mesh.AnisoMax', 1e33)
        fields = []
        fs = gmsh.model.mesh.field
        if any(isinstance(q[0], Sel) for q in refine):                # rough surface mesh, only to find out which CAD faces are meant
            gmsh.model.mesh.generate(2)
            pt, tag = _surface(gmsh)
            tri = Tri(pt, np.zeros(len(pt), int), names)
            for q in refine:
                if isinstance(q[0], Sel):
                    s = q[0].a if hasattr(q[0], 'names') else q[0]
                    hit = s.mask(tri)
                    tg = [int(k) for k in np.unique(tag[hit]) if tri.area[hit & (tag == k)].sum() > 0.5 * tri.area[tag == k].sum()]
                    if not tg:
                        print(f'   NOTE refine: no face found for {q[0]}')
                        continue
                    d = fs.add('Distance')
                    fs.setNumbers(d, 'SurfacesList', tg)
                    fs.setNumber(d, 'Sampling', 60)
                    h = fs.add('Threshold')
                    for k, v in dict(InField=d, SizeMin=q[1], SizeMax=size, DistMin=q[1], DistMax=q[2] if len(q) > 2 else max(4 * q[1], 1.5 * size)).items():
                        fs.setNumber(h, k, v)
                    fields.append(h)
            gmsh.model.mesh.clear()
        for r_ in {repr(q): q for q in sels if isinstance(q, Ring)}.values():     # a narrow ring needs short edges, or its two circles cut each other
            w = r_.r[1] - r_.r[0]
            want = 1.8 * min(w, (max(r_.r[0], 0.3 * r_.r[1]) * w) ** 0.5)
            tg = _circles(gmsh, r_) if want < size else []
            if tg:
                d = fs.add('Distance')
                fs.setNumbers(d, 'CurvesList', tg)
                fs.setNumber(d, 'Sampling', 60)
                h = fs.add('Threshold')
                for k, v in dict(InField=d, SizeMin=want, SizeMax=size, DistMin=0.5 * w, DistMax=0.5 * w + 1.7 * (size - want)).items():
                    fs.setNumber(h, k, v)
                fields.append(h)
        for q in refine:
            if not isinstance(q[0], Sel):
                b = fs.add('Ball')
                for k, v in dict(XCenter=q[0][0], YCenter=q[0][1], ZCenter=q[0][2], Radius=q[1], Thickness=max(q[1], 1.5 * size), VIn=q[2], VOut=size).items():
                    fs.setNumber(b, k, v)
                fields.append(b)
        if view is not None:
            v = gmsh.view.add('sizes')
            P, H = view                                               # (m, 4, 3) corners, (m, 4) sizes
            gmsh.view.addListData(v, 'SS', len(P), np.concatenate([P.transpose(0, 2, 1).reshape(len(P), 12), H], 1).ravel())
            f = fs.add('PostView')
            fs.setNumber(f, 'ViewTag', v)
            fields.append(f)
        if fields:
            f = fs.add('Min')
            fs.setNumbers(f, 'FieldsList', fields)
            fs.setAsBackgroundMesh(f)
        gmsh.model.mesh.generate(2)
        if len(owner) == 1:
            gmsh.model.mesh.generate(3)
        else:                                                         # bodies are filled one after the other (their common faces are meshed already), so a narrow gap between them does no harm
            op('Mesh.MeshOnlyVisible', 1)
            for v in owner:
                for q in owner:
                    gmsh.model.setVisibility([(3, q)], int(q == v))
                gmsh.model.mesh.generate(3)
            gmsh.model.setVisibility([(3, v) for v in owner], 1)
            op('Mesh.MeshOnlyVisible', 0)
        gmsh.model.mesh.setOrder(2)
        tags, xyz, _ = gmsh.model.mesh.getNodes()
        look = np.zeros(int(tags.max()) + 1, int)
        look[tags.astype(int)] = np.arange(len(tags))
        X = xyz.reshape(-1, 3).copy()
        T, B = [], []
        for v, i in sorted(owner.items()):
            ty, _, en = gmsh.model.mesh.getElements(3, v)
            if 11 not in ty:                                          # gmsh can leave a body empty without an error
                raise RuntimeError(f'{names[i]} got no elements')
            for k, e in zip(ty, en):
                if k == 11:
                    T.append(look[e.astype(int)].reshape(-1, 10))
                    B.append(np.full(len(T[-1]), i))
        if not T:
            raise RuntimeError('gmsh made no elements')
        T, B = np.vstack(T), np.concatenate(B)
        cadface = _cad_faces(gmsh, look)
    finally:
        gmsh.finalize()
    v = X[T[:, 1:4]] - X[T[:, :1]]
    neg = np.linalg.det(v) < 0
    T[neg] = T[neg][:, [0, 2, 1, 3, 6, 5, 4, 7, 9, 8]]
    used, inv = np.unique(T, return_inverse=True)
    m = Mesh()
    m.X, m.T, m.B, m.names = X[used], inv.reshape(T.shape), B, names
    _which_face(m, used, len(X), *cadface)
    got = np.bincount(B, np.abs(np.linalg.det(v)) / 6, len(names))
    for i in range(len(names)):
        if abs(got[i] / cad[i] - 1) > 0.06:                           # straight elements on coarse round faces lose or win a little
            raise RuntimeError(f'{names[i]}: the mesh has {got[i]:.0f} mm3, the CAD part {cad[i]:.0f}')
    m.mended = _repair(m)                                             # elements that lost their curved edges
    m.straightened = int(m.mended.sum())
    P = m.X[m.T[:, :4]]
    L2 = sum(((P[:, i] - P[:, j]) ** 2).sum(1) for i, j in EDGE)
    q = 12 * (np.abs(np.linalg.det(P[:, 1:] - P[:, :1])) / 2) ** (2 / 3) / L2       # 1 = even tetrahedron, 0 = flat
    m.flat = P[q < 0.01].mean(1)
    _join(m, bonds)
    m.cad_volume, m.overlap, m.size, m.diag = cad, overlap, size, diag
    m.time = time.time() - t0
    return m


def _cut_faces(occ, s):
    """flat CAD faces for a Ring or Rect"""
    if isinstance(s, Ring):
        p = s.point()
        n = np.eye(3)[s.i]
        u = np.eye(3)[_others(s.i)[0]]
        w = [occ.addCurveLoop([occ.addCircle(*p, r, zAxis=list(n), xAxis=list(u))]) for r in (s.r[1], s.r[0]) if r > 0]
        return [occ.addPlaneSurface(w)]
    if isinstance(s, Rect):
        o = _others(s.i)
        (a0, a1), (b0, b1) = s.lim
        P = []
        for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1)):
            q = np.zeros(3)
            q[o[0]], q[o[1]], q[s.i] = a, b, s.on
            P.append(occ.addPoint(*q))
        return [occ.addPlaneSurface([occ.addCurveLoop([occ.addLine(P[i], P[(i + 1) % 4]) for i in range(4)])])]
    return []


def _circles(gmsh, s):
    """tags of the edges that lie on the two circles of a Ring"""
    out, o = [], _others(s.i)
    for _, c in gmsh.model.getEntities(1):
        a, b = [q[0] for q in gmsh.model.getParametrizationBounds(1, c)]
        p = np.array([gmsh.model.getValue(1, c, [a + t * (b - a)]) for t in (0.21, 0.55, 0.83)])
        d = np.linalg.norm(p[:, o] - s.at, axis=1)
        if np.abs(p[:, s.i] - s.on).max() < 0.01 and any(np.abs(d - r).max() < 0.02 for r in s.r if r > 0):
            out.append(c)
    return out


def _surface(gmsh):
    tags, xyz, _ = gmsh.model.mesh.getNodes()
    look = np.zeros(int(tags.max()) + 1, int)
    look[tags.astype(int)] = np.arange(len(tags))
    X = xyz.reshape(-1, 3)
    P, K = [], []
    for _, s in gmsh.model.getEntities(2):
        ty, _, en = gmsh.model.mesh.getElements(2, s)
        for k, e in zip(ty, en):
            if k == 2:
                P.append(X[look[e.astype(int)]].reshape(-1, 3, 3))
                K.append(np.full(len(P[-1]), s))
    return np.concatenate(P), np.concatenate(K)


def _cad_faces(gmsh, look):
    """corner nodes of all surface triangles, number of their CAD face, and what that face is: 1 flat, 2 cylinder, 0 other"""
    C, K, W = [], [], []
    for _, s in gmsh.model.getEntities(2):
        ty, _, en = gmsh.model.mesh.getElements(2, s)
        for k, e in zip(ty, en):
            if k == 9:
                C.append(look[e.astype(int)].reshape(-1, 6)[:, :3])
                K.append(np.full(len(C[-1]), s))
                W.append(np.full(len(C[-1]), {'Plane': 1, 'Cylinder': 2}.get(gmsh.model.getType(2, s), 0)))
    return np.vstack(C), np.concatenate(K), np.concatenate(W)


def _which_face(m, used, n, C, K, W):
    """CAD face of every element face (-1 = inside the body)"""
    new = np.full(n, -1)
    new[used] = np.arange(len(used))
    N = len(used)
    code = lambda q: (np.sort(q, 1).astype(np.int64) * np.array([N * N, N, 1], np.int64)).sum(1)
    c = code(new[C])
    o = np.argsort(c)
    e = code(m.T[:, FACE[:, :3]].reshape(-1, 3))
    i = np.minimum(np.searchsorted(c[o], e), len(c) - 1)
    hit = c[o][i] == e
    m.cad_face, m.cad_kind = np.where(hit, K[o][i], -1), np.where(hit, W[o][i], 0)


def _repair(m):
    """middle nodes on tight curves can fold an element: put those back on the straight line. Returns which elements were touched"""
    L = np.vstack([GP, np.eye(4), [(np.eye(4)[i] + np.eye(4)[j]) / 2 for i, j in EDGE]])
    D = np.array([dshape10(q) for q in L])
    todo = np.arange(len(m.T))
    touched = set()
    for _ in range(8):
        J = np.linalg.det(np.einsum('gai,eaj->egij', D, m.X[m.T[todo]]))
        ref = np.linalg.det(m.X[m.T[todo][:, 1:4]] - m.X[m.T[todo][:, :1]])
        bad = todo[J.min(1) < 0.05 * ref]
        if not len(bad):
            break
        touched.update(bad.tolist())
        for k, (i, j) in enumerate(EDGE):
            m.X[m.T[bad, 4 + k]] = 0.5 * (m.X[m.T[bad, i]] + m.X[m.T[bad, j]])
        todo = np.flatnonzero(np.isin(m.T, np.unique(m.T[bad])).any(1))
    out = np.zeros(len(m.T), bool)
    if touched:
        out[np.isin(m.T[:, 4:], np.unique(m.T[sorted(touched), 4:])).any(1)] = True
    return out


def _curved_area(X, F):
    out = 0
    for q in ((1 / 6, 1 / 6), (2 / 3, 1 / 6), (1 / 6, 2 / 3)):
        d = np.einsum('ai,eaj->eij', dshape6(*q), X[F])
        out = out + np.linalg.norm(np.cross(d[:, 0], d[:, 1]), axis=1) / 6
    return out


def _join(m, bonds):
    """bodies that touch share their nodes (glued). bonds = {(a, b): None = not joined at all, or [selectors] = joined only there}"""
    F = m.T[:, FACE].reshape(-1, 6)
    fb = np.repeat(m.B, 4)
    key = np.sort(F[:, :3], 1)
    _, first, inv, cnt = np.unique(key, axis=0, return_index=True, return_inverse=True, return_counts=True)
    inv = inv.reshape(-1)
    order = np.argsort(inv, kind='stable')
    start = np.concatenate([[0], np.cumsum(cnt)])
    two = np.flatnonzero(cnt == 2)
    a, b = order[start[two]], order[start[two] + 1]                  # the two sides of every inner face
    diff = fb[a] != fb[b]
    a, b = a[diff], b[diff]
    m.contact, m.seam = {}, np.zeros((0, 2), int)
    N = len(m.X)
    joined = np.ones(len(a), bool)
    if len(a):
        lo, hi = np.minimum(fb[a], fb[b]), np.maximum(fb[a], fb[b])
        tri = Tri(m.X[F[a][:, :3]], fb[a], m.names, m.cad_kind[a])
        for i, j in {(int(p), int(q)) for p, q in zip(lo, hi)}:
            k = (lo == i) & (hi == j)
            pair = (m.names[i], m.names[j])
            rule = (bonds or {}).get(pair, (bonds or {}).get(pair[::-1], 'glued'))
            if rule != 'glued':
                hit = np.zeros(len(a), bool)
                for s in rule or ():
                    h = s.mask(tri) & k
                    if not h.any():
                        raise ValueError(f'{pair}: the parts do not touch at {s}')
                    hit |= h
                joined[k] = hit[k]
            area = _curved_area(m.X, F[a])
            m.contact[pair] = dict(area=float(area[k].sum()), joined=float(area[k & joined].sum()))
    if not joined.all():                                              # give every body its own copy of a node, except where a joined face links them
        nb = len(m.names)
        code = m.T * nb + m.B[:, None]
        u, inv2 = np.unique(code, return_inverse=True)
        T = inv2.reshape(m.T.shape)
        fa, fb2 = F[a[joined]], fb[a[joined]]
        i1 = np.searchsorted(u, (fa * nb + fb2[:, None]).ravel())
        i2 = np.searchsorted(u, (fa * nb + fb[b[joined]][:, None]).ravel())
        from scipy.sparse.csgraph import connected_components
        nn, lab = connected_components(sp.coo_matrix((np.ones(len(i1)), (i1, i2)), shape=(len(u), len(u))), directed=False)
        old = u // nb
        X = np.zeros((nn, 3))
        X[lab] = m.X[old]
        m.T = lab[T]
        # seam pairs with the normal from the first to the second body
        op = ~joined
        fo = F[a[op]]
        p1 = lab[np.searchsorted(u, (fo * nb + fb[a[op]][:, None]).ravel())]
        p2 = lab[np.searchsorted(u, (fo * nb + fb[b[op]][:, None]).ravel())]
        nrm = np.repeat(Tri(m.X[fo[:, :3]], fo[:, 0] * 0, m.names).n, 6, axis=0)
        pr, ix = np.unique(np.column_stack([p1, p2]), axis=0, return_index=True)
        ok = pr[:, 0] != pr[:, 1]
        m.seam, m.seam_n = pr[ok], nrm[ix][ok]
        m.X = X
        F = m.T[:, FACE].reshape(-1, 6)
    # free surface: faces that belong to one element only
    key = np.sort(F[:, :3], 1)
    _, first, cnt = np.unique(key, axis=0, return_index=True, return_counts=True)
    k = np.sort(first[cnt == 1])
    m.F, m.FB = F[k], np.repeat(m.B, 4)[k]
    m.Fcad, m.Fmended = m.cad_face[k], np.repeat(m.mended, 4)[k]
    m.tri = Tri(m.X[m.F[:, :3]], m.FB, m.names, m.cad_kind[k])
    assert len(m.X) == m.T.max() + 1 and N


def sharp_edges(m, limit=20.0):
    """nodes on inside corners without a radius, and on the edge of joints. Uses the curved shape of the elements, so fillets do not count.
    Two elements on the same CAD face never make a corner. Next to elements that had to be made straight the limit is 50 degrees"""
    F = m.F
    ends = [(0, 1, 2, 3), (1, 2, 0, 4), (2, 0, 1, 5)]
    at = [(0.5, 0.0), (0.5, 0.5), (0.0, 0.5)]
    E, Nn, Tt, W = [], [], [], np.tile(np.arange(len(F)), 3)
    for (i, j, k, mid), q in zip(ends, at):
        d = np.einsum('ai,eaj->eij', dshape6(*q), m.X[F])
        n = np.cross(d[:, 0], d[:, 1])
        n /= np.linalg.norm(n, axis=1)[:, None]
        t = m.X[F[:, j]] - m.X[F[:, i]]
        t /= np.linalg.norm(t, axis=1)[:, None]
        E.append(np.column_stack([np.sort(F[:, [i, j]], 1), F[:, mid]]))
        Nn.append(n)
        Tt.append(np.cross(n, t))                                    # points into the triangle
    E, Nn, Tt = np.vstack(E), np.vstack(Nn), np.vstack(Tt)
    o = np.lexsort((E[:, 1], E[:, 0]))
    E, Nn, Tt, W = E[o], Nn[o], Tt[o], W[o]
    same = (E[1:, 0] == E[:-1, 0]) & (E[1:, 1] == E[:-1, 1])
    i = np.flatnonzero(same)
    ang = np.degrees(np.arctan2(-np.sum(Tt[i + 1] * Nn[i], 1), np.sum(Tt[i + 1] * Tt[i], 1))) % 360        # angle of the material between the faces
    ang = np.where(ang < 5, 360, ang)
    a, b = W[i], W[i + 1]
    lim = np.where(m.Fmended[a] | m.Fmended[b], 50.0, limit)
    lim[(m.Fcad[a] == m.Fcad[b]) & (m.FB[a] == m.FB[b]) & (np.sum(Nn[i] * Nn[i + 1], 1) > 0)] = 400.0
    m.edge_lines = E[i[np.abs(ang - 180) > lim]]                      # all visible edges, for the pictures
    return np.unique(E[i[ang > 180 + lim]])


# ================================================================ model
class Model:
    def __init__(self, title):
        self.title, self.bodies, self.mats = title, [], []
        self.supports, self.loads, self.probes, self.bonds, self.combos, self.ties, self.filled = [], [], [], {}, {}, [], {}

    # ---- parts
    def add(self, name, source, material='6061', layers=None, load='short', frame=None, params=None, patch=None, simplify=1.0, holes=0, keep=(), **change):
        """source: see geometry.py. layers: print direction of a printed part ('z' = layers lie flat in x-y). load: 'short' or 'held'.
        frame: (origin, x, y, z) moves the part. layers is the direction in the script of the part, it turns with the frame.
        holes: round holes up to this diameter are filled, for big plates with many threads. Only for holes far from the stressed place.
        keep: points (x, y, z) of holes that stay open all the same"""
        if name in [b[0] for b in self.bodies]:
            raise ValueError(f'there is already a body called {name!r}')
        sh = geometry.place(geometry.solid(source, params, patch, simplify), frame)
        if layers is not None and frame is not None:
            v = np.eye(3)['xyz'.index(layers.strip('+-'))] if isinstance(layers, str) else np.asarray(layers, float)
            layers = np.array(frame[1:], float).T @ v
        if holes:
            sh, n = geometry.fill_holes(sh, holes, keep)
            self.filled[name] = f'{n} holes up to {holes:g} mm filled'
            print(f'   {name}: {self.filled[name]}')
        self.bodies.append((name, sh))
        self.mats.append(material if isinstance(material, Material) else Material(material, layers, load, **change))
        return self

    def screws(self, a, b, rings):
        """bodies a and b hold together only in these rings (clamped area of the screws), everywhere else they may slide and open"""
        self.bonds[(a, b)] = list(rings)

    def loose(self, a, b):
        """a and b touch but are not joined"""
        self.bonds[(a, b)] = None

    def tie(self, a, b, gap=0.15, name='bonded'):
        """glue over a small gap: faces a follow faces b where they are not further apart than gap mm (bonded tenon, bearing seat with
        clearance, press fit). a: the smaller or finer face. Use .of('body') so that a and b lie on different bodies"""
        self.ties.append(dict(a=a, b=b, gap=gap, name=name))

    # ---- supports
    def fix(self, sel, name=None, free=''):
        """no movement at all. With Ring(): area clamped by a screw head or washer. free='x': may still move along x (a rail block)"""
        if free:
            v = np.array([np.nan if c in free else 0.0 for c in 'xyz'])
            return self.prescribe(sel, lambda x: np.tile(v, (len(x), 1)), name or f'held, free along {free}')
        self.supports.append(dict(kind='fix', sel=sel, name=name or 'fixed'))

    def slide(self, sel, name=None, symmetry=False):
        """no movement square to the face, free along it (flat or round)"""
        self.supports.append(dict(kind='slide', sel=sel, name=name or 'sliding', quiet=symmetry))

    def symmetry(self, sel, name='symmetry'):
        self.slide(sel, name, True)

    def cylinder(self, cyl, radial=True, axial=False, turning=False, name=None):
        """pin or bearing in a hole: choose which movements are stopped"""
        self.supports.append(dict(kind='cyl', sel=cyl, dirs=(radial, axial, turning), name=name or 'cylinder support'))

    def spring(self, sel, k, name=None):
        """elastic support: k = (kx, ky, kz) in N/mm for the whole area together (a rail block, a rubber stop, a bearing)"""
        self.supports.append(dict(kind='spring', sel=sel, k=np.asarray(k, float), name=name or 'spring support'))

    def prescribe(self, sel, fn, name='given movement'):
        """fn(points) -> displacement (n, 3) in mm, nan = this direction stays free"""
        self.supports.append(dict(kind='given', sel=sel, fn=fn, name=name))

    # ---- loads
    def _load(self, case, **d):
        self.loads.append(dict(case=case, **d))

    def force(self, sel, F, case='load', name=None):
        """force in N spread evenly over the area"""
        self._load(case, kind='force', sel=sel, F=np.asarray(F, float), name=name or 'force')

    def remote(self, sel, point, F=(0, 0, 0), M=(0, 0, 0), case='load', name=None):
        """force (N) and moment (N mm) that act at a point away from the part, spread over the area. The area stays free to bend"""
        self._load(case, kind='remote', sel=sel, point=np.asarray(point, float), F=np.asarray(F, float), M=np.asarray(M, float), name=name or 'remote load')

    def bearing(self, cyl, F, case='load', name=None):
        """pin that presses on one half of a hole, pressure like a cosine. F is the force of the pin on the part, square to the axis"""
        self._load(case, kind='bearing', sel=cyl, F=np.asarray(F, float), name=name or 'pin load')

    def pressure(self, sel, p, case='load', name=None):
        """pressure in MPa, + pushes on the surface"""
        self._load(case, kind='pressure', sel=sel, p=float(p), name=name or 'pressure')

    def traction(self, sel, fn, case='load', name=None):
        """fn(points, normals) -> stress vector in MPa on the surface"""
        self._load(case, kind='traction', sel=sel, fn=fn, name=name or 'surface load')

    def weight(self, direction=(0, 0, -1), g=1.0, case='load', name=None):
        d = np.asarray(direction, float)
        self._load(case, kind='body', a=d / np.linalg.norm(d) * g * G, name=name or f'own weight x {g:g}')

    def accelerate(self, a, case='load', name=None):
        """the part is accelerated by a in m/s2: its mass pulls the other way"""
        self._load(case, kind='body', a=-np.asarray(a, float), name=name or 'acceleration')

    def combine(self, name, **factors):
        """extra load case = sum of other cases times a factor"""
        self.combos[name] = factors

    def save_step(self, folder=OUT):
        """writes every body as it is calculated (parameters changed, small chamfers and text left out), for a check in another program"""
        from build123d import export_step
        os.makedirs(folder, exist_ok=True)
        out = []
        for n, s in self.bodies:
            out.append(os.path.join(folder, ''.join(c if c.isalnum() else '_' for c in f'{self.title}_{n}'.lower()) + '.step'))
            export_step(s, out[-1])
        return out

    # ---- probes
    def probe(self, name, point, body=None):
        """stress and displacement at a point in or on the part"""
        self.probes.append(dict(name=name, point=np.asarray(point, float), body=body))

    def probe_face(self, name, sel):
        """mean displacement and turn of an area, largest stress on it"""
        self.probes.append(dict(name=name, sel=sel))

    # ---- run
    def sels(self):
        q = [s['sel'] for s in self.supports] + [d['sel'] for d in self.loads if 'sel' in d] + [d['sel'] for d in self.probes if 'sel' in d]
        for r in self.bonds.values():
            q += r or []
        for t in self.ties:
            q += [t['a'], t['b']]
        return [p for s in q for p in s.parts()]

    def default_size(self):
        """about 0.6 x the mean wall thickness (2 V / A)"""
        return min(0.6 * 2 * s.volume / s.area for _, s in self.bodies)

    @staticmethod
    def _fit(make, k, want, hard, tries=5):
        """makes elements bigger until the mesh is small enough"""
        for _ in range(tries):
            m = make(k)
            n = 3 * len(m.X)
            if n <= hard:
                return m
            k *= max((n / want) ** 0.6, 1.1)
        return None

    def _finer(self, make, k, want, hard, smallest, need):
        """the limit for the smallest element (size / 12) must not stop the refinement: first try without it, then with it"""
        m = None if smallest else self._fit(lambda q: make(q, 0.8 * need), k, want, hard, 3)
        return m or self._fit(lambda q: make(q, smallest), k, want, hard)

    def run(self, size=None, refine=(), near=None, meshes=2, finer=0.75, max_dof=180000, first_dof=None, curvature=8, smallest=None, quiet=False):
        """size: element edge in mm (default: from the wall thickness). near: results closer than this to a support or a sharp
        inside corner are listed separately (default: size, so about 0.6 x wall thickness). meshes=1: no second mesh. meshes=2: when
        the largest stress still changes by more than 5 %, a third mesh is made that is only finer around the largest values.
        max_dof: aim for the number of unknowns, about 1 GB of memory for 100,000"""
        size = size or self.default_size()
        near = near or size
        hard = 1.4 * max_dof                                          # never solve more than this
        first_dof = first_dof or (max_dof if meshes == 1 else 0.45 * max_dof)
        kw = dict(refine=refine, smallest=smallest, bonds=self.bonds)
        say = (lambda *a: None) if quiet else print
        h = size
        for tries in range(4):
            m = make_mesh(self.bodies, self.sels(), h, curvature=curvature, **kw)
            n = 3 * len(m.X)
            say(f'   mesh {len(m.T)} elements, {n} unknowns, size {h:.2f} mm, {m.time:.1f} s')
            if n <= 1.3 * first_dof or tries == 3 or h > 1.9 * size:
                break
            h *= min(max(1.1, (n / first_dof) ** 0.4), 1.4)
            curvature = max(6, curvature - 1)
            say(f'   too many unknowns, again with {h:.2f} mm')
        if n > hard:
            raise RuntimeError(f'{n} unknowns are too many: fill small holes with add(..., holes=3.4), calculate a piece of the part, or raise max_dof (1 GB for 100,000)')
        max_dof = min(max(max_dof, 1.5 * n), hard)
        out = [Solution(self, m, near)]
        say(f'   solved in {out[0].time:.1f} s')
        for _ in range(meshes - 1):
            old = out[-1]
            v, scale = old.next_sizes(max_dof, finer)
            m = self._finer(lambda k, sm: make_mesh(self.bodies, self.sels(), h * max(k, 1), curvature=int(round(curvature * (1.5 if k == 1 else 1))), view=(v[0], v[1] * k), **{**kw, 'smallest': sm}), 1.0, max_dof, hard, smallest, v[1].min())
            if m is None:
                say(f'   no finer mesh with less than {hard:.0f} unknowns')
                break
            say(f'   finer mesh {len(m.T)} elements, {3 * len(m.X)} unknowns, {m.time:.1f} s')
            out.append(Solution(self, m, near))
            say(f'   solved in {out[-1].time:.1f} s')
            old.free()
        res = Result(self, out)
        if meshes == 2 and any(not q['verdict'].get('mesh_ok', True) for q in res.data['cases'].values()):
            old = out[-1]
            m = self._finer(lambda k, sm: make_mesh(self.bodies, self.sels(), h * 1.3, curvature=curvature, view=old.zoom_sizes(k), **{**kw, 'smallest': sm}), 0.95, max_dof, hard, smallest, old.zoom_sizes(1.0)[1].min())
            if m is None:
                say(f'   no mesh that is finer at the largest stress with less than {hard:.0f} unknowns')
                return res
            say(f'   mesh finer at the largest stress: {len(m.T)} elements, {3 * len(m.X)} unknowns, {m.time:.1f} s')
            old.free()
            out.append(Solution(self, m, near))
            say(f'   solved in {out[-1].time:.1f} s')
            res = Result(self, out)
        return res


def _onto(x, P, L, best):
    """nearest place on curved 6-node triangles P (n, 6, 3) to the points x, from the first guess L. Returns distance and corner shares"""
    q = L[:, 1:].copy()
    for _ in range(8):
        d = x - np.einsum('an,nai->ni', shape6(q[:, 0], q[:, 1]), P)
        r, s = q.T
        t, o = 1 - r - s, np.zeros(len(r))
        D = np.array([[1 - 4 * t, 1 - 4 * t], [4 * r - 1, o], [o, 4 * s - 1], [4 * (t - r), -4 * r], [4 * s, 4 * r], [-4 * s, 4 * (t - s)]])
        J = np.einsum('acn,nai->nic', D, P)
        q = q + np.linalg.solve(np.einsum('nic,nid->ncd', J, J), np.einsum('nic,ni->nc', J, d)[:, :, None])[:, :, 0]
        q = np.clip(q, 0, 1)
        q /= np.maximum(q.sum(1), 1)[:, None]
    dist = np.linalg.norm(x - np.einsum('an,nai->ni', shape6(q[:, 0], q[:, 1]), P), axis=1)
    use = dist < best
    out = np.where(use[:, None], np.column_stack([1 - q.sum(1), q]), L)
    return np.where(use, dist, best), out


# ================================================================ solution on one mesh
class Solution:
    def __init__(self, model, mesh, near):
        t0 = time.time()
        self.model, self.m, self.near = model, mesh, near
        m = mesh
        self.nn = len(m.X)
        self._ties()
        self._stiffness()
        self._supports()
        self._forces()
        self._solve()
        self.time = time.time() - t0
        self._stress()
        self._zones()

    # ---- stiffness
    def _B(self, el):
        """dN/dx (e, g, 10, 3) and weights (e, g)"""
        D = np.array([dshape10(q) for q in GP])
        J = np.einsum('gai,eaj->egij', D, self.m.X[self.m.T[el]])
        det = np.linalg.det(J)
        return np.einsum('egij,gaj->egai', np.linalg.inv(J), D), det / 24

    @staticmethod
    def _strain(dN):
        """(..., 6, 30)"""
        B = np.zeros(dN.shape[:-2] + (6, 30))
        x, y, z = dN[..., 0], dN[..., 1], dN[..., 2]
        B[..., 0, 0::3], B[..., 1, 1::3], B[..., 2, 2::3] = x, y, z
        B[..., 3, 0::3], B[..., 3, 1::3] = y, x
        B[..., 4, 1::3], B[..., 4, 2::3] = z, y
        B[..., 5, 0::3], B[..., 5, 2::3] = z, x
        return B

    def _stiffness(self):
        m = self.m
        iu, ju = np.triu_indices(30)
        K = None
        self.vol, self.fbody = np.zeros(len(m.names)), None
        mass = np.zeros((self.nn, 1))
        N = shape10(GP)
        ne = len(m.T)
        for a in range(0, ne, 12000):
            el = np.arange(a, min(ne, a + 12000))
            dN, w = self._B(el)
            if w.min() <= 0:
                raise RuntimeError('folded element in the mesh, try another size')
            B = self._strain(dN)
            Dm = np.array([q.D for q in self.model.mats])[m.B[el]]
            Ke = np.zeros((len(el), 30, 30))
            for g in range(4):
                Ke += np.swapaxes(B[:, g], 1, 2) @ ((Dm * w[:, g, None, None]) @ B[:, g])
            dof = (3 * m.T[el][:, :, None] + np.arange(3)).reshape(len(el), 30)
            i, j = dof[:, iu], dof[:, ju]
            s = sp.coo_matrix((Ke[:, iu, ju].ravel(), (np.minimum(i, j).ravel(), np.maximum(i, j).ravel())), shape=(3 * self.nn,) * 2).tocsr()
            K = s if K is None else K + s
            self.vol += np.bincount(m.B[el], w.sum(1), len(m.names))
            rho = np.array([q.rho for q in self.model.mats])[m.B[el]]
            np.add.at(mass, m.T[el].ravel(), (np.einsum('eg,ga->ea', w, N) * rho[:, None]).reshape(-1, 1))
        self.K = K                                                   # upper triangle
        self.nodemass = mass[:, 0]                                   # g
        self.mass = self.vol * np.array([q.rho for q in self.model.mats])

    def mul(self, u):
        return self.K @ u + self.K.T @ u - (self.K.diagonal() * u.T).T

    # ---- areas
    def area(self, sel, what):
        k = np.flatnonzero(sel.mask(self.m.tri))
        if not len(k):
            raise ValueError(f'{what}: no face found for {sel}. "python fea.py faces ..." lists them')
        return k

    def surf(self, k):
        """points, normals and weights at the 7 integration points of the triangles k"""
        P = self.m.X[self.m.F[k]]
        d = np.einsum('gai,eaj->egij', TD, P)
        n = np.cross(d[:, :, 0], d[:, :, 1])
        J = np.linalg.norm(n, axis=2)
        return np.einsum('ga,eaj->egj', TN, P), n / J[:, :, None], J * TW

    def nodal(self, k, t, w):
        """nodal forces of a surface stress t (e, 7, 3)"""
        f = np.zeros((self.nn, 3))
        q = np.einsum('ga,egj,eg->eaj', TN, t, w)
        np.add.at(f, self.m.F[k].ravel(), q.reshape(-1, 3))
        return f

    def _ties(self):
        """every node of the first face is fastened to the nearest place of the second face"""
        m = self.m
        self.slave, self.tied, i, j, v = np.zeros(self.nn, bool), [], [], [], []
        for t in self.model.ties:
            ka, kb = self.area(t['a'], f"bond '{t['name']}'"), self.area(t['b'], f"bond '{t['name']}'")
            na = np.setdiff1d(np.unique(m.F[ka]), np.unique(m.F[kb]))
            na = na[~self.slave[na]]
            P = m.X[m.F[kb][:, :3]]
            tree = cKDTree(m.X[m.F[kb]].reshape(-1, 3))
            near = tree.query(m.X[na], k=min(24, 6 * len(kb)))[1] // 6
            best, L = np.full(len(na), np.inf), np.zeros((len(na), 3))
            tri = np.zeros(len(na), int)
            for c in range(near.shape[1]):
                e = near[:, c]
                a, u, w = P[e, 0], P[e, 1] - P[e, 0], P[e, 2] - P[e, 0]
                d = m.X[na] - a
                uu, uw, ww, du, dw = [np.einsum('ij,ij->i', *q) for q in ((u, u), (u, w), (w, w), (d, u), (d, w))]
                det = uu * ww - uw * uw
                r_, s_ = (ww * du - uw * dw) / det, (uu * dw - uw * du) / det
                l = np.clip(np.stack([1 - r_ - s_, r_, s_], 1), 0, None)
                l /= l.sum(1)[:, None]
                dist = np.linalg.norm(np.einsum('ni,nij->nj', l, P[e]) - m.X[na], axis=1)
                hit = dist < best
                best[hit], L[hit], tri[hit] = dist[hit], l[hit], e[hit]
            best, L = _onto(m.X[na], m.X[m.F[kb][tri]], L, best)          # the flat triangle is only the first guess: a round seat bulges away from it
            ok = best <= t['gap'] + 0.02
            if not ok.any():
                raise ValueError(f"bond '{t['name']}': the faces are {best.min():.2f} mm apart, more than gap = {t['gap']}")
            na, L, tri = na[ok], L[ok], tri[ok]
            F = m.F[kb][tri]
            if self.slave[F].any():
                raise ValueError(f"bond '{t['name']}': its second face is already tied to something else, swap a and b")
            N = shape6(L[:, 1], L[:, 2]).T
            self.slave[na] = True
            i.append(np.repeat(na, 6)), j.append(F.ravel()), v.append(N.ravel())
            mine = np.zeros(self.nn, bool)
            mine[na] = True
            on = mine[m.F[ka]].all(1)
            self.tied.append(dict(name=t['name'], nodes=na, bodies={m.names[b] for b in np.concatenate([m.FB[ka], m.FB[kb][tri]])}, area=float(_curved_area(m.X, m.F[ka[on]]).sum()), of=float(_curved_area(m.X, m.F[ka]).sum())))
        self.C = None
        if i:
            free = np.flatnonzero(~self.slave)
            i.append(free), j.append(free), v.append(np.ones(len(free)))
            self.C1 = sp.coo_matrix((np.concatenate(v), (np.concatenate(i), np.concatenate(j))), shape=(self.nn, self.nn)).tocsr()
            self.C = sp.kron(self.C1, sp.identity(3), format='csr')

    # ---- supports
    def _supports(self):
        m = self.m
        rows = {}                                                    # node -> list of (direction, value, number of the support)
        self.sup, self.springs = [], []
        full = np.zeros(self.nn, bool)
        for s in self.model.supports:
            k = self.area(s['sel'], f"support '{s['name']}'")
            nodes = np.unique(m.F[k])
            x, n, w = self.surf(k)
            q = dict(name=s['name'], kind=s['kind'], nodes=nodes, tri=k, area=float(w.sum()), centre=np.einsum('egj,eg->j', x, w) / w.sum(), quiet=s.get('quiet', False))
            self.sup.append(q)
            me = len(self.sup) - 1
            if s['kind'] == 'fix':
                full[nodes] = True
                continue
            if s['kind'] == 'spring':
                Me = np.einsum('ga,gb,eg->eab', TN, TN, w) / w.sum()
                T6 = m.F[k]
                i, j = np.repeat(T6, 6, 1).ravel(), np.tile(T6, (1, 6)).ravel()
                Q = sp.coo_matrix((Me.ravel(), (i, j)), shape=(self.nn, self.nn)).tocsr()
                add = sp.kron(Q, sp.diags(s['k']), format='csr')
                self.K = self.K + sp.triu(add, format='csr')
                q['K'] = add
                self.springs.append((nodes, s['k']))
                continue
            if s['kind'] == 'given':
                v = np.asarray(s['fn'](m.X[nodes]), float)
                for c in range(3):
                    for a, b in zip(nodes, v[:, c]):
                        if b == b:
                            rows.setdefault(a, []).append((np.eye(3)[c], b, me))
                continue
            if s['kind'] == 'cyl' or (isinstance(s['sel'], Cyl) and s['kind'] == 'slide'):
                c = next((p for p in s['sel'].parts() if isinstance(p, Cyl)), None)
                if c is None:
                    raise ValueError(f"support '{s['name']}' needs a Cyl selector")
                ax = np.eye(3)[c.i]
                r = m.X[nodes] - c.point()
                r -= np.outer(r @ ax, ax)
                r /= np.linalg.norm(r, axis=1)[:, None]
                for on, d in zip(s.get('dirs', (True, False, False)), (r, np.tile(ax, (len(nodes), 1)), np.cross(ax, r))):
                    if on:
                        for a, b in zip(nodes, d):
                            rows.setdefault(a, []).append((b, 0.0, me))
                continue
            nn = np.zeros((self.nn, 3))                              # sliding on any face: mean normal at the node, one per flat direction
            for d in np.unique(np.round(m.tri.n[k], 4), axis=0) if len(np.unique(np.round(m.tri.n[k], 4), axis=0)) <= 6 else [None]:
                if d is None:
                    np.add.at(nn, m.F[k].ravel(), np.repeat(m.tri.n[k] * m.tri.area[k][:, None], 6, 0))
                    for a in nodes:
                        rows.setdefault(a, []).append((nn[a] / np.linalg.norm(nn[a]), 0.0, me))
                else:
                    kk = k[np.linalg.norm(m.tri.n[k] - d, axis=1) < 1e-3]
                    for a in np.unique(m.F[kk]):
                        rows.setdefault(a, []).append((d / np.linalg.norm(d), 0.0, me))
        clash = [a for a in rows if self.slave[a]] + np.flatnonzero(full & self.slave).tolist()
        if clash:
            raise ValueError(f'a support touches a bonded face near {np.round(m.X[clash[0]], 2)}: support the other body of the bond there')
        # free directions of every node -> P with u = P q + u0
        self.u0 = np.zeros(3 * self.nn)
        part = [a for a in rows if not full[a]]
        plain = ~full & ~self.slave
        plain[part] = False
        i = [(3 * np.flatnonzero(plain)[:, None] + np.arange(3)).ravel()]
        j = [np.arange(len(i[0]))]
        v = [np.ones(len(i[0]))]
        n = len(i[0])
        self.con = {}
        for a in part:
            N = np.array([q[0] for q in rows[a]])
            g = np.array([q[1] for q in rows[a]])
            U, S, Vt = np.linalg.svd(N)
            r = int((S > 1e-3).sum())
            self.con[a] = Vt[:r]
            if g.any():
                self.u0[3 * a:3 * a + 3] = np.linalg.pinv(N, rcond=1e-3) @ g
            for d in Vt[r:]:
                c = np.flatnonzero(np.abs(d) > 1e-14)
                i.append(3 * a + c)
                j.append(np.full(len(c), n))
                v.append(d[c])
                n += 1
        self.P = sp.coo_matrix((np.concatenate(v), (np.concatenate(i), np.concatenate(j))), shape=(3 * self.nn, n)).tocsr()
        if self.C is not None:
            self.P, self.u0 = (self.C @ self.P).tocsr(), self.C @ self.u0
        self.full, self.rows = full, rows
        self._can_move()

    def _can_move(self):
        """six rigid movements of every connected piece must be stopped"""
        from scipy.sparse.csgraph import connected_components
        T = self.m.T
        link = sp.coo_matrix((np.ones(len(T) * 9), (np.repeat(T[:, 0], 9), T[:, 1:].ravel())), shape=(self.nn, self.nn)).tocsr()
        if self.C is not None:
            link = link + abs(self.C1)
        nc, lab = connected_components(link, directed=False)
        for c in range(nc):
            on = lab == c
            x0 = self.m.X[on].mean(0)
            L = np.ptp(self.m.X[on], axis=0).max()
            R = []

            def rigid(a, d):
                r = (self.m.X[a] - x0) / L
                return np.concatenate([d, np.cross(r, d)], -1)
            f = np.flatnonzero(on & self.full)
            for d in np.eye(3):
                R.append(rigid(f, np.tile(d, (len(f), 1))))
            for a, d in self.con.items():
                if on[a]:
                    R.append(rigid(np.full(len(d), a), d))
            for nodes, k in self.springs:
                q = nodes[on[nodes]]
                for d, kk in zip(np.eye(3), k):
                    if kk > 0:
                        R.append(rigid(q, np.tile(d, (len(q), 1))))
            R = np.vstack(R) if R else np.zeros((1, 6))
            U, S, Vt = np.linalg.svd(R.T @ R)
            if S[-1] < 1e-7 * max(S[0], 1e-30) or S[0] == 0:
                b = self.m.names[int(self.m.B[np.flatnonzero(on[T[:, 0]])[0]])]
                d = Vt[-1]
                raise RuntimeError(f"'{b}' can still move or turn freely (movement {np.round(d[:3], 2)}, turn {np.round(d[3:], 2)}): add a support")

    # ---- loads
    def _spread(self, k, F, M, point):
        """stress a + b x r on the area, a and b chosen so that force and moment about the point are exact"""
        x, n, w = self.surf(k)
        A = w.sum()
        c = np.einsum('egj,eg->j', x, w) / A
        r = x - c
        Mc = M + np.cross(point - c, F)
        I = np.einsum('eg,egi,egi->', w, r, r) * np.eye(3) - np.einsum('eg,egi,egj->ij', w, r, r)
        ev = np.linalg.eigvalsh(I)
        if ev[0] < 1e-9 * ev[-1]:
            raise ValueError('area is too thin to take a moment')
        return self.nodal(k, F / A + np.cross(np.linalg.solve(I, Mc), r), w)

    def _forces(self):
        m, md = self.m, self.model
        self.cases = list(dict.fromkeys(d['case'] for d in md.loads)) or ['given movement']
        f = np.zeros((len(self.cases), self.nn, 3))
        self.load = []
        for d in md.loads:
            c = self.cases.index(d['case'])
            q = dict(name=d['name'], case=d['case'], kind=d['kind'])
            if d['kind'] == 'body':
                g = self.nodemass[:, None] * d['a'] * 1e-3           # g x m/s2 = mN
                q.update(F=g.sum(0), at=(m.X * self.nodemass[:, None]).sum(0) / self.nodemass.sum())
            else:
                k = self.area(d['sel'], f"load '{d['name']}'")
                x, n, w = self.surf(k)
                q.update(tri=k, area=float(w.sum()))
                ctr = np.einsum('egj,eg->j', x, w) / w.sum()
                if d['kind'] == 'force':
                    g = self.nodal(k, np.broadcast_to(d['F'] / w.sum(), x.shape), w)
                    q.update(at=ctr, F=d['F'])
                elif d['kind'] == 'remote':
                    g = self._spread(k, d['F'], d['M'], d['point'])
                    q.update(at=d['point'], F=d['F'], M=d['M'])
                elif d['kind'] == 'pressure':
                    g = self.nodal(k, -d['p'] * n, w)
                    q.update(at=ctr, F=g.sum(0))
                elif d['kind'] == 'traction':
                    g = self.nodal(k, d['fn'](x, n), w)
                    q.update(at=ctr, F=g.sum(0))
                else:
                    g = self._pin(k, x, n, w, d)
                    q.update(at=d['sel'].parts()[0].point() if hasattr(d['sel'].parts()[0], 'point') else ctr, F=d['F'])
            q['f'] = g
            f[c] += g
            self.load.append(q)
        for nm, fac in md.combos.items():
            f = np.concatenate([f, sum(v * f[self.cases.index(k)] for k, v in fac.items())[None]])
            self.cases.append(nm)
        self.f = f

    def _pin(self, k, x, n, w, d):
        """normal pressure p = max(0, b . n), b found so that the sum is exactly F (n looks out of the material, into the hole)"""
        F = d['F']
        cyl = next(q for q in d['sel'].parts() if isinstance(q, Cyl))
        ax = np.eye(3)[cyl.i]
        if abs(F @ ax) > 1e-6 * np.linalg.norm(F):
            raise ValueError(f"pin load '{d['name']}' must be square to the axis")
        o = _others(cyl.i)
        b = -F[o] / w.sum()
        for _ in range(60):                                           # Newton steps, piecewise linear so a few are enough
            s = np.einsum('egi,i->eg', n[:, :, o], b)
            on = (s > 0) * w
            R = -np.einsum('eg,eg,egi->i', on, s, n[:, :, o]) - F[o]
            if np.linalg.norm(R) < 1e-10 * np.linalg.norm(F):
                break
            b = b + np.linalg.solve(np.einsum('eg,egi,egj->ij', on, n[:, :, o], n[:, :, o]), R)
        p = np.maximum(np.einsum('egi,i->eg', n[:, :, o], b), 0)
        return self.nodal(k, -p[:, :, None] * n, w)

    # ---- solve
    def _solve(self):
        f = self.f.reshape(len(self.cases), -1).T
        rhs = self.P.T @ (f - self.mul(np.repeat(self.u0[:, None], f.shape[1], 1)))
        Ks = self.K + self.K.T - sp.diags(self.K.diagonal())
        A = sp.triu((self.P.T @ Ks @ self.P).tocsr(), format='csr')
        A.sort_indices()
        del Ks
        try:
            from pypardiso import PyPardisoSolver
            s = PyPardisoSolver(mtype=2)
            s.set_iparm(1, 1), s.set_iparm(2, 2), s.set_iparm(8, 2), s.set_iparm(10, 8), s.set_iparm(18, -1)
            s.factorize(A)
            q = s.solve(A, np.asfortranarray(rhs))
            s.free_memory(everything=True)
        except ImportError:
            from scipy.sparse.linalg import splu
            q = splu((A + sp.triu(A, 1).T).tocsc()).solve(rhs)
        q = q.reshape(rhs.shape)
        u = self.P @ q + self.u0[:, None]
        back = self.mul(u)
        r_ = back - f
        if self.C is not None:                                       # inside a bond the glue pulls on both faces: that is no support force
            r_ = self.C.T @ r_
        self.back = r_.T.reshape(len(self.cases), -1, 3)             # forces of the supports on the part
        for s_ in self.sup:                                           # springs are inside K: take their force out separately
            if 'K' in s_:
                s_['R'] = -(s_['K'] @ u).T.reshape(len(self.cases), -1, 3)
        self._share()
        self.u = u.T.reshape(len(self.cases), -1, 3)
        self.energy = 0.5 * np.einsum('ij,ij->j', u, back)
        self.work = np.einsum('cij,cij->c', self.f, self.u)
        self.ndof = len(q)
        res = self.P.T @ (f - back)
        self.residual = float(np.abs(res).max() / max(np.abs(f).max(), np.abs(back).max(), 1e-30))
        if self.residual > 1e-6 or not np.isfinite(u).all():
            raise RuntimeError(f'solver did not balance (rest {self.residual:.1e}): is a part held well enough?')

    def _share(self):
        """force of every support by itself. Where two supports meet at an edge, each gets the part in the directions that it holds"""
        hard = [k for k, d in enumerate(self.sup) if d['kind'] != 'spring']
        n = np.zeros(self.nn, int)
        for k in hard:
            n[self.sup[k]['nodes']] += 1
        for k in hard:
            d = self.sup[k]
            d['F'] = self.back[:, d['nodes']] * (n[d['nodes']] == 1)[None, :, None]
        for a in np.flatnonzero(n > 1):
            who = [(k, int(np.searchsorted(self.sup[k]['nodes'], a))) for k in hard if a in self._nodeset(k)]
            V, K = [], []
            for k, i in who:
                for v in np.eye(3) if self.sup[k]['kind'] == 'fix' else [q[0] for q in self.rows.get(a, ()) if q[2] == k]:
                    V.append(v), K.append((k, i))
            if V:
                c = np.linalg.pinv(np.array(V).T, rcond=1e-6) @ self.back[:, a].T
                for (k, i), v, q in zip(K, V, c):
                    self.sup[k]['F'][:, i] += np.outer(q, v)

    def _nodeset(self, k):
        d = self.sup[k]
        if 'set' not in d:
            d['set'] = set(d['nodes'].tolist())
        return d['set']

    # ---- stress
    def _stress(self):
        m = self.m
        nb = len(m.names)
        code = m.T * nb + m.B[:, None]                                # a glued node has one stress per body
        self.rkey, inv = np.unique(code, return_inverse=True)
        self.rt = inv.reshape(m.T.shape)
        self.rn, self.rb = self.rkey // nb, self.rkey % nb
        nr = len(self.rkey)
        cnt = np.bincount(self.rt[:, :4].ravel(), minlength=nr).astype(float)
        self.sig, self.jump = [], []
        ed = np.array(EDGE)
        for u in self.u:
            S = np.zeros((nr, 6))
            Sc = np.zeros((len(m.T), 4, 6))
            for a in range(0, len(m.T), 20000):
                el = np.arange(a, min(len(m.T), a + 20000))
                dN, _ = self._B(el)
                g = np.einsum('egai,eaj->egij', dN, u[m.T[el]])       # du_j / dx_i
                e = np.stack([g[..., 0, 0], g[..., 1, 1], g[..., 2, 2], g[..., 0, 1] + g[..., 1, 0], g[..., 1, 2] + g[..., 2, 1], g[..., 0, 2] + g[..., 2, 0]], -1)
                D = np.array([q.D for q in self.model.mats])[m.B[el]]
                s = np.einsum('eij,egj->egi', D, e)
                Sc[el] = np.einsum('cg,egi->eci', EXTRA, s)
            np.add.at(S, self.rt[:, :4].ravel(), Sc.reshape(-1, 6))
            S /= np.maximum(cnt, 1)[:, None]
            self.jump.append(np.abs(von_mises((Sc - S[self.rt[:, :4]]).reshape(-1, 6)).reshape(-1, 4)).max(1))
            mid = 0.5 * (S[self.rt[:, ed[:, 0]]] + S[self.rt[:, ed[:, 1]]])
            S[self.rt[:, 4:].ravel()] = mid.reshape(-1, 6)
            self.sig.append(S)
        self.use = [self._judge(S) for S in self.sig]

    def _judge(self, S):
        out = {}
        for b, mt in enumerate(self.model.mats):
            k = self.rb == b
            for n, v in mt.judge(S[k]).items():
                out.setdefault(n, np.zeros(len(S)))[k] = v
        return out

    def _zones(self):
        """0 free, 1 next to a support, 2 next to a sharp inside corner, a bonded face or the edge of a joint"""
        X = self.m.X
        self.zone = np.zeros(self.nn, int)
        self.sharp = np.unique(np.concatenate([sharp_edges(self.m)] + [t['nodes'] for t in self.tied]))
        if len(self.sharp):
            self.zone[cKDTree(X[self.sharp]).query(X, distance_upper_bound=self.near)[0] <= self.near] = 2
        q = [s['nodes'] for s in self.sup if not s['quiet'] and s['kind'] != 'spring']
        if q:
            self.zone[cKDTree(X[np.unique(np.concatenate(q))]).query(X, distance_upper_bound=self.near)[0] <= self.near] = 1
        self.rz = self.zone[self.rn]
        z = np.flatnonzero(self.zone)
        self.rim = np.zeros(self.nn, bool)                            # free, but the stress may still be on its way up to a support or corner
        if len(z):
            self.rim = (self.zone == 0) & (cKDTree(X[z]).query(X, distance_upper_bound=0.5 * self.near)[0] <= 0.5 * self.near)

    def next_sizes(self, max_dof, finer):
        """element sizes for a finer mesh: small where the stress still jumps from element to element"""
        m = self.m
        P = m.X[m.T[:, :4]]
        h = np.mean([np.linalg.norm(P[:, i] - P[:, j], axis=1) for i, j in EDGE], 0)
        z = self.zone[m.T[:, :4]].max(1) > 0
        k = np.ones(len(h))
        for c in range(len(self.cases)):
            vm = von_mises(self.sig[c])
            free = vm[self.rz == 0]
            ref = max(free.max() if len(free) else vm.max(), 1e-12)
            k = np.minimum(k, np.clip((0.03 * ref / np.maximum(self.jump[c], 1e-12)) ** 0.5, 0.35, 1.0))
        k[z] = np.maximum(k[z], 0.6)
        k *= finer
        n = 3 * self.nn * np.mean(k ** -3)
        s = (n / (0.7 * max_dof)) ** (1 / 3) if n > 0.7 * max_dof else 1.0
        want = h * np.minimum(k * s, 1.0)
        nd = np.full(self.nn, np.inf)
        np.minimum.at(nd, m.T[:, :4].ravel(), np.repeat(want, 4))
        return (P, nd[m.T[:, :4]]), s

    def zoom_sizes(self, elsewhere=1.0):
        """half the element size around the largest values away from supports and sharp corners, about the same as now everywhere else (gmsh makes elements a bit bigger than asked)"""
        m = self.m
        P = m.X[m.T[:, :4]]
        h = np.mean([np.linalg.norm(P[:, i] - P[:, j], axis=1) for i, j in EDGE], 0)
        nd = np.full(self.nn, np.inf)
        np.minimum.at(nd, m.T[:, :4].ravel(), np.repeat(h * elsewhere, 4))
        for c in range(len(self.cases)):
            for v in self.use[c].values():
                pk = self.peaks(v, 0, 3)
                for p in pk:
                    if p['value'] > 0.8 * pk[0]['value']:
                        d = np.linalg.norm(m.X - p['at'], axis=1)
                        k = int(np.argmin(np.where(np.isfinite(nd), d, np.inf)))
                        want = 0.45 * nd[k]
                        nd = np.minimum(nd, np.maximum(want, want + 0.35 * (d - 4 * nd[k])))
        return P, nd[m.T[:, :4]]

    def free(self):
        self.K = self.P = None

    # ---- reading values
    def case(self, name=None):
        return 0 if name is None else self.cases.index(name)

    def peaks(self, field, zone, n=4, apart=None):
        """largest values of a result (one number per result node) in a zone, not next to each other"""
        k = np.flatnonzero(self.rz == zone)
        apart = apart or max(4 * self.near, 0.04 * self.m.diag)
        out = []
        if not len(k):
            return out
        o = k[np.argsort(-field[k])]
        for _ in range(n):
            if not len(o):
                break
            i = o[0]
            x = self.m.X[self.rn[i]]
            out.append(dict(value=float(field[i]), at=[round(float(v), 2) for v in x], body=self.m.names[self.rb[i]], rim=bool(self.rim[self.rn[i]])))
            o = o[np.linalg.norm(self.m.X[self.rn[o]] - x, axis=1) > apart]
        return out

    def locate(self, x, body=None):
        """element and barycentric coordinates of a point, nearest element when it lies just outside"""
        if not hasattr(self, '_tree'):
            self._tree = cKDTree(self.m.X[self.m.T[:, :4]].mean(1))
        k = np.atleast_1d(self._tree.query(x, k=min(400, len(self.m.T)))[1])
        if body is not None:
            k = k[self.m.B[k] == self.m.names.index(body)]
        best = None
        for e in k:
            P = self.m.X[self.m.T[e]]
            L = np.full(4, 0.25)
            for _ in range(12):
                r = x - shape10(L)[0] @ P
                if np.linalg.norm(r) < 1e-10:
                    break
                try:
                    d = np.linalg.solve((dshape10(L).T @ P).T, r)
                except np.linalg.LinAlgError:
                    break
                L = L + np.array([-d.sum(), *d])
                if np.abs(L).max() > 5:
                    break
            out = max(-L.min(), 0)
            if best is None or out < best[0]:
                best = (out, e, L)
            if out < 1e-9:
                break
        out, e, L = best
        L = np.clip(L, 0, 1)
        L /= L.sum()
        miss = float(np.linalg.norm(shape10(L)[0] @ self.m.X[self.m.T[e]] - x))
        return e, L, miss

    def at(self, x, case=0, body=None):
        e, L, miss = self.locate(np.asarray(x, float), body)
        u = shape10(L)[0] @ self.u[case][self.m.T[e]]
        s = L @ self.sig[case][self.rt[e, :4]]
        return u, s, miss, int(self.m.B[e])

    def ride(self, k, case):
        """mean movement and turn of an area (best fit of a stiff plate)"""
        x, n, w = self.surf(k)
        u = np.einsum('ga,eaj->egj', TN, self.u[case][self.m.F[k]])
        A = w.sum()
        c = np.einsum('egj,eg->j', x, w) / A
        r = x - c
        I = np.einsum('eg,egi,egi->', w, r, r) * np.eye(3) - np.einsum('eg,egi,egj->ij', w, r, r)
        return np.einsum('egj,eg->j', u, w) / A, np.linalg.lstsq(I, np.einsum('eg,egj->j', w, np.cross(r, u)), rcond=1e-9)[0], c


# ================================================================ result
def _f(v, n=4):
    return [round(float(q), n) for q in v]


def _sig(v, n=4):
    return float(f'{float(v):.{n}g}')


def _free(name, used):
    """a name that is not taken yet"""
    k, n = 2, name
    while n in used:
        n, k = f'{name} ({k})', k + 1
    return n


def _stiff(p):
    if 'moves_mm' in p:
        return f"{p['moves_mm']:g} mm" + (f", {p['N_per_mm']:g} N/mm" if p['N_per_mm'] else '')
    return f"{p['turns_deg']:g} deg" + (f", {p['Nm_per_deg']:g} N m per degree" if p['Nm_per_deg'] else '')


class Result:
    def __init__(self, model, sols):
        self.model, self.sols = model, sols
        self.s = sols[-1]
        self.data = self._collect()

    def _one(self, s, c):
        """numbers of one case on one mesh"""
        md = self.model
        q = dict(von_mises_MPa={}, used={}, probes={})
        vm = von_mises(s.sig[c])
        zones = ('free', 'support', 'corner')
        for z, n in enumerate(zones):
            q['von_mises_MPa'][n] = [dict(value=_sig(p['value']), at=p['at'], body=p['body']) for p in s.peaks(vm, z)]
        q['largest_free_MPa'] = {b: _sig(vm[k].max()) for i, b in enumerate(s.m.names) if (k := (s.rb == i) & (s.rz == 0)).any()}
        for nm, v in s.use[c].items():
            q['used'][nm] = {n: [dict(share=_sig(p['value']), MPa=_sig(p['value'] * self._limit(nm, p['body'])), allowed_MPa=self._limit(nm, p['body']), at=p['at'], body=p['body'], rim=p['rim'])
                                 for p in s.peaks(v, z, 3)] for z, n in enumerate(zones)}
        ab = np.linalg.norm(s.u[c], axis=1)
        i = int(ab.argmax())
        q['largest_displacement_mm'] = dict(value=_sig(ab[i]), at=_f(s.m.X[i], 2))
        q['strain_energy_mJ'] = _sig(s.energy[c])
        q['stiffness'] = {}
        alone = sum(d['case'] == s.cases[c] for d in s.load) == 1 and not s.u0.any()       # with several loads force / movement is no stiffness
        for d in s.load:
            if d['case'] == s.cases[c] and d['kind'] in ('force', 'remote', 'bearing'):
                F = np.linalg.norm(d['F'])
                M = np.linalg.norm(d.get('M', 0))
                if F > 0 and not M:                                   # movement of the load point along the force = work / force
                    v = float(np.sum(d['f'] * s.u[c]) / F)
                    q['stiffness'][_free(d['name'], q['stiffness'])] = dict(force_N=_sig(F), moves_mm=_sig(v), N_per_mm=_sig(F / v) if v and alone else None)
                elif M and not F:
                    v = float(np.sum(d['f'] * s.u[c]) / M)
                    q['stiffness'][_free(d['name'], q['stiffness'])] = dict(moment_Nmm=_sig(M), turns_deg=_sig(np.degrees(v)), Nm_per_deg=_sig(M / 1000 / np.degrees(v)) if v and alone else None)
        for p in md.probes:
            if 'point' in p:
                u, sg, miss, b = s.at(p['point'], c, p['body'])
                e = dict(at=_f(p['point'], 3), body=s.m.names[b], u_mm=[_sig(v) for v in u], u_total_mm=_sig(np.linalg.norm(u)), von_mises_MPa=_sig(von_mises(sg[None])[0]),
                         stress_MPa=dict(zip(('xx', 'yy', 'zz', 'xy', 'yz', 'zx'), [_sig(v) for v in sg])))
                if miss > 0.05:
                    e['note'] = f'point lies {miss:.2f} mm outside the part, nearest point used'
            else:
                k = s.area(p['sel'], f"probe '{p['name']}'")
                u, t, ctr = s.ride(k, c)
                own = np.unique(s.m.F[k][:, :3] * len(s.m.names) + s.m.FB[k][:, None])
                e = dict(centre=_f(ctr, 3), u_mm=[_sig(v) for v in u], u_total_mm=_sig(np.linalg.norm(u)), turn_deg=[_sig(v) for v in np.degrees(t)],
                         von_mises_max_MPa=_sig(vm[np.searchsorted(s.rkey, own)].max()))
            q['probes'][p['name']] = e
        F = s.f[c].sum(0)
        x0 = s.m.X.mean(0)
        R, tot = {}, np.zeros(3)
        for k, d in enumerate(s.sup):
            v = d['R'][c][d['nodes']] if 'R' in d else d['F'][c]
            nm = d['name'] if d['name'] not in R else f"{d['name']} ({k + 1})"
            R[nm] = dict(F_N=_f(v.sum(0), 3), M_Nmm=_f(np.cross(s.m.X[d['nodes']] - d['centre'], v).sum(0), 2), about=_f(d['centre'], 2))
        tot = s.back[c].sum(0) + sum((d['R'][c].sum(0) for d in s.sup if 'R' in d), np.zeros(3))
        Mo = np.cross(s.m.X - x0, s.f[c] + s.back[c] + sum((d['R'][c] for d in s.sup if 'R' in d), np.zeros((s.nn, 3)))).sum(0)
        q['reactions'] = dict(supports=R, load_sum_N=_f(F, 4), support_sum_N=_f(tot, 4), rest_N=_sig(np.linalg.norm(F + tot), 2), rest_moment_Nmm=_sig(np.linalg.norm(Mo), 2))
        if len(s.m.seam):
            g = np.einsum('ij,ij->i', s.u[c][s.m.seam[:, 1]] - s.u[c][s.m.seam[:, 0]], s.m.seam_n)
            q['loose_faces'] = dict(deepest_overlap_mm=_sig(max(-g.min(), 0)), widest_gap_mm=_sig(max(g.max(), 0)), share_that_overlaps=_sig((g < -1e-6).mean(), 2))
        return q

    def _limit(self, nm, body):
        mt = self.model.mats[self.s.m.names.index(body)]
        if not mt.printed:                                             # metal glued to a printed part: it has only one limit
            return mt.allow
        return mt.across if nm == 'across layers' else mt.along

    def _collect(self):
        s = self.s
        out = dict(title=self.model.title, note='Calculated, not measured. Linear statics: small movement, no plastic flow, no contact.', units='mm, N, MPa, g, mJ',
                   bodies={n: dict(material=mt.info(), mass_g=_sig(s.mass[i]), volume_mm3=_sig(s.vol[i], 6), cad_volume_mm3=_sig(s.m.cad_volume[i], 6)) for i, (n, mt) in enumerate(zip(s.m.names, self.model.mats))},
                   supports=[dict(name=d['name'], kind=d['kind'], area_mm2=_sig(d['area']), where=repr(q['sel'])) for d, q in zip(s.sup, self.model.supports)],
                   loads=[dict(name=d['name'], case=d['case'], kind=d['kind'], F_N=_f(d['F'], 4), M_Nmm=_f(d.get('M', (0, 0, 0)), 3), at=_f(d['at'], 3), where=repr(q.get('sel', 'whole part'))) for d, q in zip(s.load, self.model.loads)],
                   near_mm=_sig(s.near), meshes=[dict(elements=len(q.m.T), unknowns=q.ndof, size_mm=_sig(q.m.size), seconds=_sig(q.m.time + q.time, 3), straightened=q.m.straightened) for q in self.sols],
                   contact={' + '.join(k): dict(touching_mm2=_sig(v['area']), joined_mm2=_sig(v['joined'])) for k, v in s.m.contact.items()}, filled_holes=self.model.filled, bonded_over_a_gap={t['name']: dict(area_mm2=_sig(t['area']), of_mm2=_sig(t['of'])) for t in s.tied}, cases={})
        old = [{n: self._one(q, i) for i, n in enumerate(q.cases)} for q in self.sols[:-1]]
        for i, n in enumerate(s.cases):
            q = self._one(s, i)
            if old:
                q['convergence'] = self._compare(old[-1][n], q)
            q['verdict'] = self._verdict(q)
            out['cases'][n] = q
        w = []
        for i, b in enumerate(s.m.names):
            if abs(s.vol[i] / s.m.cad_volume[i] - 1) > 0.01:
                w.append(f'{b}: mesh volume is {100 * (s.vol[i] / s.m.cad_volume[i] - 1):+.1f} % off the CAD volume')
            if self.model.mats[i].d.get('rubber'):
                w.append(f'{b}: rubber bends far, linear statics is only a first guess')
            if self.model.mats[i].printed and self.model.mats[i].layers is None:
                w.append(f'{b}: printed part without a layer direction, the weak direction is NOT checked')
        for t in s.tied:
            if t['area'] < 0.95 * t['of']:
                w.append(f"bond '{t['name']}': only {t['area']:.0f} of {t['of']:.0f} mm2 of the first face lie within the gap and are bonded")
        if len(s.m.names) > 1:
            used = {b for k in s.m.contact for b in k} | {b for t in s.tied for b in t['bodies']}
            for b in s.m.names:
                if b not in used:
                    w.append(f'{b} touches no other body: it is calculated alone. Even a gap of 0.002 mm separates bodies, use tie() if they are bonded')
        if s.m.overlap > 0.01:
            w.append(f'bodies overlap by {s.m.overlap:.2f} mm3, the shared volume was given to the first one')
        for n, q in out['cases'].items():
            if q.get('loose_faces', {}).get('deepest_overlap_mm', 0) > 0.002:
                w.append(f"case {n}: loose faces sink into each other by up to {q['loose_faces']['deepest_overlap_mm']:.3f} mm. In reality they press on each other: the real joint is stiffer and the stress near the screws is different")
            if q['largest_displacement_mm']['value'] > 0.03 * s.m.diag:
                w.append(f"case {n}: moves more than 3 % of its size, linear statics is getting wrong")
        if len(s.m.flat):
            w.insert(0, f'{len(s.m.flat)} flat elements near {[round(float(v), 1) for v in s.m.flat[0]]}: stress there is not to be trusted. Usual cause: two edges that almost lie on each other, for example a Ring that misses the real hole by a hair')
        out['warnings'] = w
        return out

    @staticmethod
    def _compare(a, b):
        r = {}

        def put(k, x, y):
            if x or y:
                r[k] = dict(first=x, finer=y, change_percent=round(100 * (y - x) / max(abs(x), abs(y)), 2))
        for z in ('free', 'support', 'corner'):
            x, y = a['von_mises_MPa'][z], b['von_mises_MPa'][z]
            if x and y:
                put(f'von Mises max, {z}', x[0]['value'], y[0]['value'])
        for k in b['used']:
            x, y = a['used'][k]['free'], b['used'][k]['free']
            if x and y:
                put(f'used strength, {k}', x[0]['share'], y[0]['share'])
        put('largest displacement', a['largest_displacement_mm']['value'], b['largest_displacement_mm']['value'])
        put('strain energy', a['strain_energy_mJ'], b['strain_energy_mJ'])
        for n in b['probes']:
            put(f'{n}: movement', a['probes'][n]['u_total_mm'], b['probes'][n]['u_total_mm'])
            k = 'von_mises_MPa' if 'von_mises_MPa' in b['probes'][n] else 'von_mises_max_MPa'
            put(f'{n}: stress', a['probes'][n][k], b['probes'][n][k])
        return r

    def _verdict(self, q):
        """margin = allowed / found, from the places away from supports and sharp corners"""
        best = None
        for nm, z in q['used'].items():
            if z['free'] and (best is None or z['free'][0]['share'] > best[1]['share']):
                best = (nm, z['free'][0])
        o = {}
        if best and best[1]['share'] > 0:
            o = dict(judged_by=best[0], found_MPa=best[1]['MPa'], allowed_MPa=best[1]['allowed_MPa'], margin=_sig(1 / best[1]['share'], 3), at=best[1]['at'], body=best[1]['body'], ok=best[1]['share'] <= 1)
            if best[1]['rim']:
                o['rim'] = 'the largest value lies at the rim of the zone around a support or sharp corner, the stress still rises toward it'
            mt = self.model.mats[self.s.m.names.index(best[1]['body'])]
            vm = q['largest_free_MPa'].get(o['body'])
            if mt.yield_ and vm:
                o['yield_margin'] = _sig(mt.yield_ / vm, 3)
        near = max(((z[n][0]['share'], nm, n, z[n][0]) for nm, z in q['used'].items() for n in ('support', 'corner') if z[n]), default=None, key=lambda t: t[0])
        if near and near[0] > 0.75:                                   # these values change with the mesh, so warn early
            o['look_at'] = f"{near[1]} reaches {near[3]['MPa']:g} MPa next to a {'support' if near[2] == 'support' else 'sharp inside corner'} at {near[3]['at']}: this number depends on the mesh, add a radius or judge it by hand"
        c = q.get('convergence', {}).get(f"used strength, {o.get('judged_by')}")
        if c:
            o['mesh_change_percent'] = c['change_percent']
            o['mesh_ok'] = abs(c['change_percent']) <= (15 if 'rim' in o else 5)
        return o

    # ---- output
    def row(self, case=None):
        """the few numbers a sweep needs"""
        c = case or self.s.cases[0]
        q = self.data['cases'][c]
        v = q['verdict']
        r = dict(mass_g=_sig(self.s.mass.sum()), stress_MPa=v.get('found_MPa'), allowed_MPa=v.get('allowed_MPa'), margin=v.get('margin'), von_mises_MPa=q['von_mises_MPa']['free'][0]['value'] if q['von_mises_MPa']['free'] else None,
                 moves_mm=q['largest_displacement_mm']['value'], energy_mJ=q['strain_energy_mJ'],
                 at_corners_MPa=q['von_mises_MPa']['corner'][0]['value'] if q['von_mises_MPa'].get('corner') else None, at_supports_MPa=q['von_mises_MPa']['support'][0]['value'] if q['von_mises_MPa'].get('support') else None,
                  check_by_hand='yes' if 'look_at' in v else 'no', mesh_ok={True: 'yes', False: 'no'}.get(v.get('mesh_ok'), 'only one mesh'))
        for n, k in q['stiffness'].items():
            r['stiffness_' + n.replace(' ', '_')] = k.get('N_per_mm', k.get('Nm_per_deg'))
        for n, p in q['probes'].items():
            r['u_' + n.replace(' ', '_')] = p['u_total_mm']
        if 'mesh_change_percent' in v:
            r['mesh_change_percent'] = v['mesh_change_percent']
        return r

    def show(self):
        d = self.data
        print(f"\n{d['title']}   (calculated)")
        for n, b in d['bodies'].items():
            m = b['material']
            print(f"   {n}: {m['name']}, {b['mass_g']:g} g, allowed {m['allowed_MPa']:g} MPa" + (f" along / {m['allowed_across_layers_MPa']:g} across layers" if 'allowed_across_layers_MPa' in m else '') + f" ({m['load']})")
        for n, b in d['contact'].items():
            print(f"   {n}: touch on {b['touching_mm2']:g} mm2, joined on {b['joined_mm2']:g} mm2")
        for n, b in d['bonded_over_a_gap'].items():
            print(f"   {n}: {b['area_mm2']:g} of {b['of_mm2']:g} mm2 bonded")
        print('   meshes: ' + ' -> '.join(f"{q['unknowns']} unknowns" for q in d['meshes']))
        for n, q in d['cases'].items():
            v = q['verdict']
            print(f'  case {n}')
            if v:
                print(f"   {'NOT OK' if not v.get('ok') else 'OK  ' if v.get('mesh_ok', True) else 'NOT SURE'} margin {v.get('margin')}: {v.get('found_MPa')} of {v.get('allowed_MPa')} MPa ({v.get('judged_by')}) in {v.get('body')} at {v.get('at')}" + ('' if v.get('mesh_ok', True) else f"   MESH NOT FINE ENOUGH: {v['mesh_change_percent']:+g} % between the last two meshes"))
                if 'rim' in v:
                    print('   note: ' + v['rim'])
                if 'look_at' in v:
                    print('   LOOK ' + v['look_at'])
            for z in ('free', 'support', 'corner'):
                p = q['von_mises_MPa'][z]
                if p:
                    print(f"   von Mises, {dict(free='free areas', support='next to supports', corner='sharp corners')[z]:17s}" + '   '.join(f"{k['value']:g} at {k['at']}" for k in p[:3]))
            print(f"   moves up to {q['largest_displacement_mm']['value']:g} mm at {q['largest_displacement_mm']['at']}, strain energy {q['strain_energy_mJ']:g} mJ")
            for k, p in q['stiffness'].items():
                print(f'   {k}: {_stiff(p)}')
            for k, p in q['probes'].items():
                print(f"   probe {k}: u {p['u_mm']} mm, von Mises {p.get('von_mises_MPa', p.get('von_mises_max_MPa'))} MPa" + (f"   {p['note']}" if 'note' in p else ''))
            r = q['reactions']
            print(f"   balance: loads {r['load_sum_N']} N, supports {r['support_sum_N']} N, rest {r['rest_N']:g} N, {r['rest_moment_Nmm']:g} N mm")
            for k, p in q.get('convergence', {}).items():
                if not k.startswith(('von Mises max, s', 'von Mises max, c', 'used')):
                    print(f"   finer mesh: {k}: {p['first']:g} -> {p['finer']:g} ({p['change_percent']:+g} %)")
        for w in d['warnings']:
            print('   WARNING ' + w)
        return self

    def _name(self, name):
        import re
        return name or re.sub(r'[^A-Za-z0-9]+', '_', self.model.title).strip('_').lower()

    def save(self, name=None, folder=OUT):
        os.makedirs(folder, exist_ok=True)
        f = os.path.join(folder, self._name(name) + '.json')
        with open(f, 'w', encoding='utf8') as h:
            json.dump(self.data, h, indent=1)
        return f

    def picture(self, name=None, case=None, folder=OUT, **kw):
        import picture
        os.makedirs(folder, exist_ok=True)
        out = []
        for c in ([case] if case else self.s.cases):
            f = os.path.join(folder, self._name(name) + ('_' + ''.join(k if k.isalnum() or k in '.-' else '_' for k in c) if len(self.s.cases) > 1 else '') + '.png')
            picture.draw(self, c, f, **kw)
            out.append(f)
        return out


def main(a):
    if len(a) < 2 or a[0] not in ('faces', 'mesh'):
        print(__doc__)
        return
    s = geometry.solid(a[1])
    b = s.bounding_box()
    print(f'volume {s.volume / 1000:.2f} cm3, box x {b.min.X:.2f} to {b.max.X:.2f}, y {b.min.Y:.2f} to {b.max.Y:.2f}, z {b.min.Z:.2f} to {b.max.Z:.2f}')
    if a[0] == 'faces':
        for t, ar, n in geometry.faces(s):
            print(f'{ar:10.1f} mm2  {t}' + (f'   ({n} faces)' if n > 1 else ''))
    else:
        h = float(a[2]) if len(a) > 2 else 0.6 * 2 * s.volume / s.area
        m = make_mesh([('part', s)], [], h)
        dN = np.linalg.det(m.X[m.T[:, 1:4]] - m.X[m.T[:, :1]]).sum() / 6
        print(f'size {h:.2f} mm: {len(m.T)} elements, {3 * len(m.X)} unknowns, {m.time:.1f} s, {m.straightened} straightened, straight volume {dN / 1000:.3f} cm3')


if __name__ == '__main__':
    main(sys.argv[1:])
