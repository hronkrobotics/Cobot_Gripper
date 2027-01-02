"""One table per gripper drives the overlap check, masses, pictures and exports.  Works without Fusion.

mechanical/<gripper>/table.py must define
    NAME       text
    OPENINGS   jaw openings to check, for example (0, 35, 70, 105, 140)
    groups(o)  {group name: frame} at opening o (frames.py). The first group is the fixed one.
    PARTS      {part: dict(make='module.function' or step='file.step', kind='printed'|'machined'|'bought', mat='...', bom='...',
                           col=(r, g, b) optional, g=mass in grams (optional), sup=(file, frame) optional maker CAD for the private Fusion model)}
    CH         [(group, part, frame in the group, assembly step), ...]
    FITS       [(part, part, 'why this overlap is meant'), ...], * and ? allowed
Run (from anywhere):
    python asm.py rail check [opening ...]          overlaps and small gaps
    python asm.py rail mass                         grams and centre of mass, per group
    python asm.py rail part "Spine Plate" [...]     builds single parts, prints size, writes a picture of each
    python asm.py rail render out.png [iso|front|back|left|right|top|bottom|ax,ay,az] [open=70] [show=Spine*,Rail*] [hide=Case*] [explode=1.0] [cut=y<0] [w=1600] [h=1200]
    python asm.py rail step out.step [open=0]       whole assembly with names and colours
    python asm.py rail glb out.glb                  for the website, one node per part, grouped
    python asm.py rail count                        how many of every part
    python asm.py rail lint                         what would not work in Fusion, table mistakes, steps without a text
"""
import fnmatch
import hashlib
import importlib
import math
import os
import re
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
MECH = os.path.dirname(HERE)
CACHE = os.path.join(tempfile.gettempdir(), 'gripper_cad_cache')
for _d in (HERE,):
    if _d not in sys.path:
        sys.path.insert(0, _d)
from frames import mul, matrix4                                       # noqa: E402

RHO = {'petcf': 1.31e-3, 'asagf': 1.15e-3, 'tpu': 1.21e-3, 'peba': 1.01e-3, '6061': 2.70e-3, 'steel': 7.85e-3, 'stainless': 7.9e-3, 'brass': 8.5e-3, 'pom': 1.41e-3, 'copper': 8.9e-3, 'pcb': 1.9e-3}
COL = {'petcf': (.16, .17, .19), 'asagf': (.84, .38, .13), 'tpu': (.94, .50, .16), 'peba': (.93, .93, .90), '6061': (.78, .80, .82), 'steel': (.60, .61, .63), 'stainless': (.68, .69, .71),
       'brass': (.80, .65, .30), 'pom': (.93, .93, .93), 'copper': (.72, .45, .20), 'pcb': (.05, .35, .20)}


def _files():
    out = {}
    mine = (os.path.join(MECH, 'common'), GRIP, HERE)
    far = [d for d in reversed(sys.path) if os.path.normcase(os.path.abspath(d)).startswith(os.path.normcase(MECH) + os.sep) and d not in mine]      # a table may add folders, for example the hand above its bench tools
    for d in (*far, *mine):
        if os.path.isdir(d):
            for f in os.listdir(d):
                if f.endswith('.py'):
                    out[f[:-3]] = os.path.join(d, f)
    return out


def _deps(mod, files, seen):
    if mod in seen or mod not in files:
        return seen
    s = open(files[mod], encoding='utf8').read()
    seen[mod] = s
    for m in re.findall(r'^\s*(?:from|import)\s+([\w, ]+)', s, re.M):
        for q in m.replace(' as ', ',').split(','):
            q = q.strip().split(' ')[0]
            q = 'fx_local' if q == 'fx' else q
            _deps(q, files, seen)
    return seen


def made_key(make):
    """name in the cache of a part that a script makes: changes with every script it uses"""
    h = hashlib.sha1(b'3')
    for k, v in sorted(_deps(make.split('.')[0], _files(), {}).items()):
        h.update(k.encode() + v.encode())
    h.update(make.encode())
    return h.hexdigest()[:20]


class Asm:
    def __init__(self, name):
        global GRIP
        self.name = name
        GRIP = self.dir = name if os.path.isabs(name) else os.path.join(MECH, name)
        for d in (os.path.join(MECH, 'common'), self.dir):
            if d not in sys.path:
                sys.path.insert(0, d)
        self.T = importlib.import_module('table')
        self.meshes, self.shapes, self.vol = {}, {}, {}

    # ---- geometry
    def _key(self, part):
        d = self.T.PARTS[part]
        if 'make' in d:
            return made_key(d['make'])
        f = self.step_file(part)
        st = os.stat(f)
        return hashlib.sha1(f'3{f}{st.st_size}{st.st_mtime_ns}'.encode()).hexdigest()[:20]

    def step_file(self, part):
        f = self.T.PARTS[part]['step']
        for d in ('', self.dir, os.path.join(MECH, 'common', 'step'), os.path.join(MECH, 'bought', 'step'), os.path.join(self.dir, 'step')):
            q = os.path.join(d, f)
            if os.path.exists(q):
                return q
        raise FileNotFoundError(f'{part}: {f}')

    def shape(self, part):
        """build123d solid or compound"""
        if part in self.shapes:
            return self.shapes[part]
        import cadkit_local                                            # noqa: F401
        import fx_local
        d = self.T.PARTS[part]
        if 'make' in d:
            from build123d import export_brep, import_brep
            os.makedirs(CACHE, exist_ok=True)
            f = os.path.join(CACHE, self._key(part) + '.brep')
            if os.path.exists(f):
                s = import_brep(f)
            else:
                m, fn = d['make'].split('.')
                fx_local.REG.pop(part, None)
                getattr(importlib.import_module(m), fn)()
                if part not in fx_local.REG:
                    raise RuntimeError(f"{d['make']} did not make a part called {part}: {list(fx_local.REG)}")
                s = fx_local.REG[part]
                if not s.is_valid:
                    s = s.fix()
                t = f + f'.{os.getpid()}'
                export_brep(s, t)
                os.replace(t, f)
        else:
            from build123d import import_step
            s = import_step(self.step_file(part))
        s.label = part
        self.shapes[part] = s
        return s

    def mesh(self, part):
        """(vertices, triangles) of a part, cached on disk"""
        if part in self.meshes:
            return self.meshes[part]
        import numpy as np
        os.makedirs(CACHE, exist_ok=True)
        f = os.path.join(CACHE, self._key(part) + '.npz')
        if os.path.exists(f):
            q = np.load(f)
            v, t, vol = q['v'], q['t'], float(q['vol'])
        else:
            s = self.shape(part)
            vs, ts, n, vol = [], [], 0, 0.0
            for so in (s.solids() or [s]):
                a, b = so.tessellate(0.03, 0.25)
                a = np.array([[p.X, p.Y, p.Z] for p in a]).round(5)
                u, inv = np.unique(a, axis=0, return_inverse=True)
                b = inv.reshape(-1)[np.array(b)]
                b = b[(b[:, 0] != b[:, 1]) & (b[:, 1] != b[:, 2]) & (b[:, 0] != b[:, 2])]
                vs.append(u); ts.append(b + n); n += len(u)
                vol += so.volume
            v, t = np.vstack(vs), np.vstack(ts)
            tmp = f + f'.{os.getpid()}.npz'
            np.savez_compressed(tmp, v=v, t=t, vol=vol)
            os.replace(tmp, f)
        self.meshes[part] = (v, t)
        self.vol[part] = vol
        return v, t

    def place(self, opening):
        """[(index, group, part, world frame, step), ...]"""
        g = self.T.groups(opening)
        return [(i, c[0], c[1], mul(g[c[0]], c[2]), c[3]) for i, c in enumerate(self.T.CH)]

    def world_mesh(self, part, f):
        import numpy as np
        v, t = self.mesh(part)
        m = np.array(matrix4(f))
        return v @ m[:3, :3].T + m[:3, 3], t

    # ---- checks
    @staticmethod
    def closed(v, t):
        """closed mesh for exact overlap volumes, None when the mesh has holes"""
        import manifold3d as m3
        import numpy as np
        for merge in (False, True):
            try:
                me = m3.Mesh(vert_properties=v.astype(np.float32), tri_verts=t.astype(np.uint32))
                if merge:
                    me.merge()
                m = m3.Manifold(me)
                if m.status() == m3.Error.NoError and not m.is_empty() and m.volume() > 0:
                    return m
            except m3.ManifoldError:
                pass
        return None

    def why(self, a, b):
        for x, y, w in self.T.FITS:
            if (fnmatch.fnmatch(a, x) and fnmatch.fnmatch(b, y)) or (fnmatch.fnmatch(b, x) and fnmatch.fnmatch(a, y)):
                return w
        return None

    def check(self, openings=None, gap=0.3, quiet=False, show_meant=False):
        import manifold3d as m3
        import numpy as np
        ops = tuple(openings or self.T.OPENINGS)
        man, bad_mesh = {}, []
        for part in {c[1] for c in self.T.CH}:
            v, t = self.mesh(part)
            m = self.closed(v, t)
            if m is None:
                bad_mesh.append(part)
                m = m3.Manifold.hull_points(v.astype(np.float32))
            man[part] = m
        if bad_mesh:
            print('checked with their outer hull only (mesh not closed):', ', '.join(sorted(bad_mesh)))
        first = next(iter(self.T.groups(ops[0])))
        clash, meant, tight = {}, {}, {}
        for k, o in enumerate(ops):
            P = self.place(o)
            M = [man[p].transform(np.array(matrix4(f))[:3]) for _, _, p, f, _ in P]
            B = np.array([m.bounding_box() for m in M])
            for i in range(len(P)):
                near = np.where(np.all((B[i, :3] < B[i + 1:, 3:] + gap) & (B[i, 3:] > B[i + 1:, :3] - gap), axis=1))[0] + i + 1
                for j in near:
                    if P[i][1] == P[j][1] and k:
                        continue
                    a, b = P[i][2], P[j][2]
                    q = M[i] ^ M[j]
                    vol = 0.0 if q.is_empty() else q.volume()
                    deep = 2 * vol / q.surface_area() if vol > 0 else 0
                    key = tuple(sorted((a, b)))
                    if vol > 0.5 and deep > 0.02:
                        w = self.why(a, b)
                        if w and w.startswith('cone seat') and vol > 5.0:         # a cone that only touches: more than this is a hole that is too narrow
                            w = None
                        d = meant if w else clash
                        e = d.setdefault(key, [0, 0.0, set(), w])
                        e[0] += 1; e[1] = max(e[1], vol); e[2].add(o)
                    elif P[i][1] != P[j][1] and not self.why(a, b):
                        g = M[i].min_gap(M[j], gap + 0.01)
                        if g < gap and g < tight.get(key, (9, 0))[0]:
                            tight[key] = (round(g, 2), o)
        if not quiet:
            print(f'{len(self.T.CH)} parts, openings {ops}, fixed group {first}')
            for (a, b), (n, v, s, _) in sorted(clash.items(), key=lambda q: -q[1][1]):
                print(f'   CLASH  {a} <> {b}: {v:.1f} mm3 at opening {sorted(s)}')
            print('clashes:', len(clash), '| meant overlaps:', len(meant), '| moving gaps under', gap, 'mm:', len(tight))
            for (a, b), (g, o) in sorted(tight.items(), key=lambda q: q[1][0])[:25]:
                print(f'   gap {g:.2f} at {o}: {a} / {b}')
            if show_meant:
                for (a, b), (n, v, s, w) in sorted(meant.items(), key=lambda q: -q[1][1]):
                    print(f'   meant {v:.1f} mm3: {a} / {b} ({w})')
        return clash, meant, tight

    def grams(self, part):
        d = self.T.PARTS[part]
        if 'g' in d:
            return d['g']
        self.mesh(part)
        return self.vol[part] * RHO[d['mat']] * d.get('fill', 1.0)

    def mass(self, opening=0):
        """{group: (grams, centre)}, total last"""
        import numpy as np
        import trimesh
        out, tot = {}, [0.0, np.zeros(3)]
        cen = {}
        for _, g, part, f, _ in self.place(opening):
            if part not in cen:
                v, t = self.mesh(part)
                m = trimesh.Trimesh(v, t, process=False)
                cen[part] = m.center_mass if m.is_watertight and m.volume > 0 else v.mean(0)
            w = self.grams(part)
            m = np.array(matrix4(f))
            c = m[:3, :3] @ cen[part] + m[:3, 3]
            e = out.setdefault(g, [0.0, np.zeros(3)])
            e[0] += w; e[1] += w * c
            tot[0] += w; tot[1] += w * c
        r = {k: (v[0], (v[1] / v[0]).round(1).tolist()) for k, v in out.items()}
        r['TOTAL'] = (tot[0], (tot[1] / tot[0]).round(1).tolist())
        return r

    # ---- pictures
    def colour(self, part):
        d = self.T.PARTS[part]
        c = d.get('col') or COL.get(d.get('mat'), (.6, .6, .65))
        return tuple(q / 255 for q in c) if max(c) > 1 else tuple(c)

    def render(self, path, view='iso', open=0, show=None, hide=None, explode=0.0, cut=None, w=1600, h=1200, items=None):
        import numpy as np
        import vtk
        from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
        ren = vtk.vtkRenderer()
        ren.SetBackground(1, 1, 1)
        sel = lambda n, pat: any(fnmatch.fnmatch(n, q.strip()) for q in pat.split(','))
        P = items if items is not None else self.place(float(open))
        ax = getattr(self.T, 'explode', None)
        for i, g, part, f, step in P:
            if (show and not sel(part, show)) or (hide and sel(part, hide)):
                continue
            v, t = self.world_mesh(part, f)
            if explode:
                v = v + (np.array(ax(g, part, f, step)) if ax else np.array(f[0]) * 0.6) * float(explode)
            poly = vtk.vtkPolyData()
            pts = vtk.vtkPoints(); pts.SetData(numpy_to_vtk(v.astype(np.float32), deep=1))
            cel = vtk.vtkCellArray()
            cel.SetCells(len(t), numpy_to_vtkIdTypeArray(np.hstack([np.full((len(t), 1), 3), t]).astype(np.int64).ravel(), deep=1))
            poly.SetPoints(pts); poly.SetPolys(cel)
            src = poly
            if cut:
                k, sg, c = re.match(r'([xyz])([<>])(-?[\d.]+)', cut).groups()
                n = [0, 0, 0]; n['xyz'.index(k)] = 1 if sg == '>' else -1
                o = [0, 0, 0]; o['xyz'.index(k)] = float(c)
                pl = vtk.vtkPlane(); pl.SetNormal(*n); pl.SetOrigin(*o)
                pc = vtk.vtkPlaneCollection(); pc.AddItem(pl)
                cl = vtk.vtkClipClosedSurface(); cl.SetInputData(poly); cl.SetClippingPlanes(pc); cl.Update()
                src = cl.GetOutput()
                if not src.GetNumberOfPoints():
                    continue
            nm = vtk.vtkPolyDataNormals(); nm.SetInputData(src); nm.SetFeatureAngle(28); nm.SplittingOn(); nm.Update()
            mp = vtk.vtkPolyDataMapper(); mp.SetInputData(nm.GetOutput()); mp.ScalarVisibilityOff()
            a = vtk.vtkActor(); a.SetMapper(mp)
            pr = a.GetProperty(); pr.SetColor(*self.colour(part)); pr.SetAmbient(.28); pr.SetDiffuse(.72); pr.SetSpecular(.18); pr.SetSpecularPower(20)
            ren.AddActor(a)
            fe = vtk.vtkFeatureEdges(); fe.SetInputData(src); fe.SetFeatureAngle(28); fe.BoundaryEdgesOff(); fe.NonManifoldEdgesOff(); fe.ColoringOff(); fe.Update()
            em = vtk.vtkPolyDataMapper(); em.SetInputData(fe.GetOutput()); em.ScalarVisibilityOff()
            em.SetResolveCoincidentTopologyToPolygonOffset(); em.SetRelativeCoincidentTopologyLineOffsetParameters(-1, -1)
            ea = vtk.vtkActor(); ea.SetMapper(em); ea.GetProperty().SetColor(.08, .08, .10); ea.GetProperty().SetLineWidth(1.1); ea.GetProperty().LightingOff()
            ren.AddActor(ea)
        win = vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.SetMultiSamples(8); win.SetSize(int(w), int(h)); win.AddRenderer(ren)
        V = dict(iso=(1, -1.6, .9), front=(0, -1, 0), back=(0, 1, 0), left=(-1, 0, 0), right=(1, 0, 0), top=(0, 0, 1), bottom=(0, 0, -1), isoback=(-1, 1.6, .9))
        d = V[view] if view in V else tuple(float(q) for q in view.split(','))
        cam = ren.GetActiveCamera()
        cam.SetFocalPoint(0, 0, 0); cam.SetPosition(*d); cam.SetViewUp(*((0, 1, 0) if abs(d[2]) > .95 * math.sqrt(sum(q * q for q in d)) else (0, 0, 1)))
        cam.ParallelProjectionOn(); ren.ResetCamera(); cam.Zoom(1.25)
        lk = vtk.vtkLightKit(); lk.AddLightsToRenderer(ren)
        win.Render()
        g = vtk.vtkWindowToImageFilter(); g.SetInput(win); g.ReadFrontBufferOff(); g.Update()
        wr = vtk.vtkPNGWriter(); wr.SetFileName(path); wr.SetInputConnection(g.GetOutputPort()); wr.Write()
        win.Finalize()
        return path

    # ---- exports
    def step(self, path, open=0):
        import copy
        from build123d import Color, Compound, Location, export_step, Plane
        groups = {}
        for _, g, part, f, _ in self.place(float(open)):
            s = copy.copy(self.shape(part)).moved(Plane(origin=f[0], x_dir=f[1], z_dir=f[3]).location)
            s.label = part
            if not getattr(s, 'children', None) or not any(c.color for c in s.children):
                s.color = Color(*self.colour(part))
            groups.setdefault(g, []).append(s)
        c = Compound(label=self.T.NAME, children=[Compound(label=g, children=v) for g, v in groups.items()])
        export_step(c, path)
        return path

    def glb(self, path):
        import numpy as np
        import trimesh
        sc = trimesh.Scene()
        G = self.T.groups(self.T.OPENINGS[0])
        for g, f in G.items():
            sc.graph.update(frame_to=g, frame_from='world', matrix=np.array(matrix4(f)) * 1.0)
        for i, (g, part, f, step) in enumerate(self.T.CH):
            if part not in sc.geometry:
                v, t = self.mesh(part)
                m = trimesh.Trimesh(v, t, process=False)
                m = trimesh.graph.smooth_shade(m, angle=0.5)
                m.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(name=part, baseColorFactor=[int(255 * q) for q in self.colour(part)] + [255], metallicFactor=.6 if self.T.PARTS[part].get('mat') in ('6061', 'steel', 'stainless', 'brass') else .05, roughnessFactor=.45))
                sc.geometry[part] = m
            sc.graph.update(frame_to=f'{part} #{i} step{step}', frame_from=g, matrix=np.array(matrix4(f)), geometry=part)
        sc.export(path)
        return path


def lint(A):
    """things that work here but not in Fusion, and mistakes in the table"""
    import json
    T, bad, src = A.T, [], {}
    for d in T.PARTS.values():
        if 'make' in d:
            _deps(d['make'].split('.')[0], _files(), src)
    kit = {f[:-3] for f in os.listdir(HERE) if f.endswith('.py')}
    for m, text in sorted(src.items()):
        if m not in kit:
            for i, line in enumerate(text.splitlines(), 1):
                if re.search(r'build123d|\bOCP\b|\.shape\b|\._apply|\._tool|\bSolid\.', line.split('#')[0]):
                    bad.append(f'{m}.py:{i}: works only without Fusion, use tool/combine/spin/hole/rod/word/mirror: {line.strip()[:90]}')
    placed, G = {c[1] for c in T.CH}, set(T.groups(T.OPENINGS[0]))
    bad += [f'placed but not in PARTS: {n}' for n in sorted(placed - set(T.PARTS))] + [f'in PARTS but not placed: {n}' for n in sorted(set(T.PARTS) - placed)]
    bad += [f'unknown group: {g}' for g in sorted({c[0] for c in T.CH} - G)]
    for n, d in T.PARTS.items():
        if 'make' not in d:
            try:
                A.step_file(n)
            except FileNotFoundError as e:
                bad.append(f'no STEP file for {e}')
        bad += [f'{n}: no {k}' for k in ('kind', 'mat', 'bom') if not d.get(k)]
    bad += [f'table.py has no {k} (needed for Fusion, see asm_fusion.py)' for k in ('DOC', 'JOINTS', 'LINKS', 'DRIVE') if not hasattr(T, k)]
    f = os.path.join(A.dir, 'steps.json')
    if os.path.exists(f):
        text = json.load(open(f, encoding='utf8'))['steps']
        have, only_tests = {q['step'] for q in text}, {q['step'] for q in text if any(w in q['title'].lower() for w in ('test', 'trial'))}      # a step with tests or a trial may come without a part
        bad += [f'step {k} has no text in steps.json' for k in sorted({c[3] for c in T.CH} - have)] + [f'step {k} in steps.json has no part' for k in sorted(have - {c[3] for c in T.CH} - only_tests)]
    else:
        bad.append('no steps.json (texts of the build steps, format in dev/site/README.md)')
    print('\n'.join(bad) if bad else 'nothing found')
    return bad


def main(a):
    t0 = time.time()
    A = Asm(a[0])
    cmd, rest = a[1], a[2:]
    kw = dict(q.split('=', 1) for q in rest if '=' in q and not q.startswith('cut')) | {'cut': q[4:] for q in rest if q.startswith('cut=')}
    pos = [q for q in rest if '=' not in q and not q.startswith('cut')]
    code = 0
    if cmd == 'check':
        clash, _, _ = A.check([float(q) for q in pos if q != 'meant'] or None, show_meant='meant' in pos)
        code = 1 if clash else 0
    elif cmd == 'mass':
        for o in (A.T.OPENINGS[0], A.T.OPENINGS[-1]):
            print('opening', o)
            for k, (g, c) in A.mass(o).items():
                print(f'   {k:14s} {g:7.1f} g  centre {c}')
        seen = {}
        for c in A.T.CH:
            seen[c[1]] = seen.get(c[1], 0) + 1
        for n, k in sorted(seen.items(), key=lambda q: -A.grams(q[0]) * q[1])[:30]:
            print(f'   {A.grams(n) * k:7.1f} g  {k} x {n} ({A.T.PARTS[n].get("mat")})')
    elif cmd == 'part':
        for n in pos:
            s = A.shape(n)
            q = s.bounding_box()
            A.mesh(n)
            print(f'{n}: {A.vol[n] / 1000:.2f} cm3, {A.grams(n):.1f} g, size {q.size.X:.2f} x {q.size.Y:.2f} x {q.size.Z:.2f}, from ({q.min.X:.2f}, {q.min.Y:.2f}, {q.min.Z:.2f}), solids {len(s.solids())}, valid {s.is_valid}')
            from frames import I as I0
            out = kw.get('dir') or os.path.join(A.dir, 'shots')
            os.makedirs(out, exist_ok=True)
            for v in (kw.get('views') or 'iso,isoback').split(','):
                print('  ', A.render(os.path.join(out, f"{n.replace(' ', '_')}_{v}.png"), v, items=[(0, '', n, I0, 0)], w=900, h=700))
    elif cmd == 'render':
        print(A.render(pos[0], pos[1] if len(pos) > 1 else 'iso', **{k: (float(v) if k in ('open', 'explode', 'w', 'h') else v) for k, v in kw.items()}))
    elif cmd == 'step':
        print(A.step(pos[0], float(kw.get('open', 0))))
    elif cmd == 'glb':
        print(A.glb(pos[0]))
    elif cmd == 'lint':
        code = 1 if lint(A) else 0
    elif cmd == 'count':
        seen = {}
        for c in A.T.CH:
            seen[c[1]] = seen.get(c[1], 0) + 1
        for n, k in sorted(seen.items()):
            print(f'{k:3d} x {n:34s} {A.T.PARTS[n]["kind"]:9s} {A.T.PARTS[n].get("mat", "")}  bom: {A.T.PARTS[n].get("bom", "")}')
        unused = set(A.T.PARTS) - set(seen)
        if unused:
            print('in PARTS but not placed:', sorted(unused))
    else:
        print(__doc__)
        code = 2
    print(f'({time.time() - t0:.1f} s)')
    return code


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1:]))
