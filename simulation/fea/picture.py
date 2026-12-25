"""One picture per load case, same look for every part: loads and supports, movement, stress from two sides, and the numbers.
Drawn off screen with VTK, text and scales with matplotlib. Units on every scale."""
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                                      # noqa: E402
import numpy as np                                                   # noqa: E402
from matplotlib.colors import LinearSegmentedColormap                # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
INK, SOFT, RULE = '#191919', '#666666', '#b8b8b8'
# one hue from light to dark for "how much"; orange means "above the scale"
STRESS = LinearSegmentedColormap.from_list('stress', ['#eef4fb', '#c4dcf7', '#8fbdf0', '#4c95e6', '#1f69bf', '#123f78', '#08203f'])
MOVE = LinearSegmentedColormap.from_list('move', ['#eef8f4', '#bfe9dc', '#7fd3bb', '#2fb594', '#0c8268', '#06493b'])
OVER = '#f47230'
PART, HELD, PUSH, SPRING = (.86, .87, .88), '#6a4ce2', '#f47230', '#00b894'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'text.color': INK})


def _nice(v):
    if v <= 0:
        return 1.0
    e = 10 ** np.floor(np.log10(v))
    return float(next(q for q in (1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10) if q * e >= v * 0.999) * e)


def _rgb(c):
    return matplotlib.colors.to_rgb(c)


class Scene:
    def __init__(self, w, h, direction, up, centre, half):
        import vtk
        self.vtk = vtk
        self.ren = vtk.vtkRenderer()
        self.ren.SetBackground(1, 1, 1)
        self.win = vtk.vtkRenderWindow()
        self.win.SetOffScreenRendering(1)
        self.win.SetMultiSamples(8)
        self.win.SetSize(w, h)
        self.win.AddRenderer(self.ren)
        self.w, self.h = w, h
        d = np.asarray(direction, float) / np.linalg.norm(direction)
        cam = self.ren.GetActiveCamera()
        cam.ParallelProjectionOn()
        cam.SetFocalPoint(*centre)
        cam.SetPosition(*(centre + d * half * 10))
        cam.SetViewUp(*up)
        cam.SetParallelScale(half)
        self.d = d

    def fit(self, X, margin=1.06):
        """scale so that all points are inside"""
        cam = self.ren.GetActiveCamera()
        r = np.cross(cam.GetViewUp(), self.d)
        r /= np.linalg.norm(r)
        u = np.cross(self.d, r)
        a, b = X @ r, X @ u
        c = r * (a.min() + a.max()) / 2 + u * (b.min() + b.max()) / 2
        size = np.ptp(X @ self.d) + np.linalg.norm(np.ptp(X, axis=0))
        c = c + self.d * (X @ self.d).mean()
        half = max(np.ptp(b) / 2, np.ptp(a) / 2 * self.h / self.w) * margin
        cam.SetFocalPoint(*c)
        cam.SetPosition(*(c + self.d * size * 2))
        cam.SetParallelScale(half)
        self.ren.ResetCameraClippingRange()
        self.scale = half

    def _poly(self, X, cells, line=False):
        from vtkmodules.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
        vtk = self.vtk
        pd = vtk.vtkPolyData()
        p = vtk.vtkPoints()
        p.SetData(numpy_to_vtk(np.ascontiguousarray(X, float), deep=1))
        pd.SetPoints(p)
        c = vtk.vtkCellArray()
        k = cells.shape[1]
        c.SetCells(len(cells), numpy_to_vtkIdTypeArray(np.column_stack([np.full(len(cells), k), cells]).astype(np.int64).ravel(), deep=1))
        (pd.SetLines if line else pd.SetPolys)(c)
        return pd

    def add(self, X, tri, colors=None, normals=None, color=PART, opacity=1.0, light=True):
        from vtkmodules.util.numpy_support import numpy_to_vtk
        vtk = self.vtk
        pd = self._poly(X, tri)
        if normals is not None:
            a = numpy_to_vtk(np.ascontiguousarray(normals), deep=1)
            a.SetName('n')
            pd.GetPointData().SetNormals(a)
        mp = vtk.vtkPolyDataMapper()
        mp.SetInputData(pd)
        if colors is not None:
            v, cmap, top = colors
            a = numpy_to_vtk(np.ascontiguousarray(v, float), deep=1)
            pd.GetPointData().SetScalars(a)
            lut = vtk.vtkLookupTable()
            lut.SetNumberOfTableValues(256)
            for i in range(256):
                lut.SetTableValue(i, *cmap(i / 255)[:3], 1)
            lut.SetTableRange(0, top)
            lut.SetUseAboveRangeColor(1)
            lut.SetAboveRangeColor(*_rgb(OVER), 1)
            lut.Build()
            mp.SetLookupTable(lut)
            mp.SetScalarRange(0, top)
            mp.InterpolateScalarsBeforeMappingOn()
        else:
            mp.ScalarVisibilityOff()
        ac = vtk.vtkActor()
        ac.SetMapper(mp)
        q = ac.GetProperty()
        q.SetColor(*(_rgb(color) if isinstance(color, str) else color))
        q.SetAmbient(0.74 if light else 1.0)
        q.SetDiffuse(0.30 if light else 0.0)
        q.SetOpacity(opacity)
        self.ren.AddActor(ac)
        return ac

    def lines(self, X, seg, color=(.25, .25, .27), width=1.4, opacity=1.0):
        vtk = self.vtk
        mp = vtk.vtkPolyDataMapper()
        mp.SetInputData(self._poly(X, seg, True))
        mp.SetResolveCoincidentTopologyToPolygonOffset()
        ac = vtk.vtkActor()
        ac.SetMapper(mp)
        ac.GetProperty().SetColor(*color)
        ac.GetProperty().SetLineWidth(width)
        ac.GetProperty().SetOpacity(opacity)
        ac.GetProperty().LightingOff()
        self.ren.AddActor(ac)

    def arrow(self, tip, vec, length, color, double=False):
        vtk = self.vtk
        v = np.asarray(vec, float) / np.linalg.norm(vec)
        s = vtk.vtkArrowSource()
        s.SetTipLength(0.32), s.SetTipRadius(0.11), s.SetShaftRadius(0.04), s.SetTipResolution(24), s.SetShaftResolution(24)
        x = v
        y = np.cross(x, [0, 0, 1] if abs(x[2]) < 0.9 else [0, 1, 0])
        y /= np.linalg.norm(y)
        z = np.cross(x, y)
        o = np.asarray(tip) - v * length
        for shift in ((0,) if not double else (0, -0.3 * length)):
            m = vtk.vtkMatrix4x4()
            for i in range(3):
                for j, a in enumerate((x, y, z)):
                    m.SetElement(i, j, a[i] * length)
                m.SetElement(i, 3, o[i] + v[i] * shift)
            t = vtk.vtkTransform()
            t.SetMatrix(m)
            mp = vtk.vtkPolyDataMapper()
            mp.SetInputConnection(s.GetOutputPort())
            ac = vtk.vtkActor()
            ac.SetMapper(mp)
            ac.SetUserTransform(t)
            ac.GetProperty().SetColor(*_rgb(color))
            ac.GetProperty().SetAmbient(.5)
            ac.GetProperty().SetDiffuse(.6)
            self.ren.AddActor(ac)

    def shot(self):
        from vtkmodules.util.numpy_support import vtk_to_numpy
        self.win.Render()
        f = self.vtk.vtkWindowToImageFilter()
        f.SetInput(self.win)
        f.ReadFrontBufferOff()
        f.Update()
        im = f.GetOutput()
        w, h, _ = im.GetDimensions()
        a = vtk_to_numpy(im.GetPointData().GetScalars()).reshape(h, w, -1)[::-1, :, :3].copy()
        z = self.vtk.vtkFloatArray()
        self.win.GetZbufferData(0, 0, w - 1, h - 1, z)
        self.z = vtk_to_numpy(z).reshape(h, w)
        return a

    def spot(self, x):
        """pixel (from the upper left) and whether the point can be seen"""
        self.ren.SetWorldPoint(*x, 1)
        self.ren.WorldToDisplay()
        a, b, c = self.ren.GetDisplayPoint()
        i, j = int(round(a)), int(round(b))
        if not (0 <= i < self.w and 0 <= j < self.h):
            return a, self.h - b, False
        k = 4
        q = self.z[max(j - k, 0):j + k + 1, max(i - k, 0):i + k + 1]
        return a, self.h - b, bool((q >= c - 0.003).any())

    def close(self):
        self.win.Finalize()


def _directions(X):
    """views to choose from: on the biggest side of a flat part, else on three sides at once"""
    ext = np.ptp(X, axis=0)
    i = int(np.argmin(ext))
    flat = ext[i] < 0.45 * np.sort(ext)[1]
    d = np.full(3, 0.42) if flat else np.array([0.55, 0.75, 0.5])
    if flat:
        d[i] = 1.0
    elif np.argmax(ext) == 0:
        d = np.array([0.45, 0.8, 0.5])
    return [d / np.linalg.norm(d) * (a, b, c) for c in (1, -1) for b in (1, -1) for a in (1, -1)]


def _up(d):
    return np.array([0, 0, 1.0]) if abs(d[2]) < 0.8 else np.array([0, 1.0, 0])


def _best_views(X, tri, pts):
    """first view: shows place 1 and as many others as possible. Second view: shows what the first one hides"""
    c = _directions(X)
    see = []
    for d in c:
        sc = Scene(420, 254, d, _up(d), X.mean(0), 1)
        sc.add(X, tri)
        sc.fit(X)
        sc.shot()
        see.append([sc.spot(p)[2] for p in pts])
        sc.close()
    see = np.array(see, float).reshape(len(c), -1)
    n = see.shape[1]
    w = 1.0 / (1 + np.arange(n))
    from_above = np.array([0.3 if d[2] > 0 else 0 for d in c])
    a = int(np.argmax(see @ w + from_above))
    far = np.array([0.04 * (1 - c[a] @ d) for d in c])
    left = see @ (w * (1 - see[a])) + far + from_above
    left[a] = -1
    return c[a], c[int(np.argmax(left))]


def draw(res, case, path, view=None, deform=None, top=None, field='von Mises', body=None, note=None):
    """view: (x, y, z) direction from the part to the eye. deform: magnification. top: end of the stress scale in MPa.
    field: 'von Mises', or for printed parts 'along layers' or 'across layers' (then in % of the allowed stress)"""
    from fea import von_mises
    s = res.s
    m = s.m
    c = s.cases.index(case)
    D = res.data['cases'][case]
    # surface with one value per corner and body; each 6-node triangle becomes 4 flat ones
    keep = np.ones(len(m.F), bool) if body is None else m.FB == m.names.index(body)
    F, FB = m.F[keep], m.FB[keep]
    key = F * len(m.names) + FB[:, None]
    val = von_mises(s.sig[c]) if field == 'von Mises' else 100 * s.use[c][field]
    rn = np.searchsorted(s.rkey, key)
    V = val[rn].ravel()
    n = len(F)
    ix = np.arange(6 * n).reshape(n, 6)
    tri = np.vstack([ix[:, [0, 3, 5]], ix[:, [3, 1, 4]], ix[:, [5, 4, 2]], ix[:, [3, 4, 5]]])
    X0 = m.X[F].reshape(-1, 3)
    U = s.u[c][F].reshape(-1, 3)
    from fea import dshape6
    P = m.X[F]
    N = np.zeros((n, 6, 3))
    for i, q in enumerate(((0, 0), (1, 0), (0, 1), (.5, 0), (.5, .5), (0, .5))):
        d = np.einsum('ai,eaj->eij', dshape6(*q), P)
        N[:, i] = np.cross(d[:, 0], d[:, 1])
    N /= np.maximum(np.linalg.norm(N, axis=2), 1e-30)[:, :, None]
    N = N.reshape(-1, 3)
    umax = float(np.linalg.norm(U, axis=1).max())
    if deform is None:
        deform = 0.05 * m.diag / umax if umax > 0 else 1
        e = 10 ** np.floor(np.log10(max(deform, 1e-9)))
        deform = max(1.0, float(max(q for q in (1, 2, 5) if q * e <= deform * 1.0001) * e)) if deform >= 1 else 1.0
    X1 = X0 + deform * U
    ed = m.edge_lines
    seg = np.vstack([ed[:, [0, 2]], ed[:, [2, 1]]]) if len(ed) else np.zeros((0, 2), int)
    if body is not None and len(seg):
        seg = seg[np.isin(seg, np.unique(F)).all(1)]
    # which places get a number
    spots = []
    src = D['von_mises_MPa'] if field == 'von Mises' else {z: [dict(value=q['share'] * 100, at=q['at'], body=q['body']) for q in D['used'][field][z]] for z in ('free', 'support', 'corner')}
    for z, k in (('free', 3), ('support', 2), ('corner', 2)):
        spots += [(z, q) for q in src[z][:k] if body in (None, q['body']) and q['value'] > 0]
    pts = []
    for z, q in spots:
        j = int(np.argmin(np.linalg.norm(X0 - np.array(q['at']), axis=1)))
        pts.append(X1[j])
    d1, d2 = _best_views(X1, tri, pts or [X1[0]])
    if view is not None:
        d1 = np.asarray(view, float) / np.linalg.norm(view)
        d2 = d1 * (-1, -1, 1 if abs(d1[2]) < 0.8 else -1)
    hold = [q['tri'][keep[q['tri']]] for q in s.load + s.sup if 'tri' in q and q.get('case', case) in (case, *res.model.combos.get(case, ()))]
    d0 = d1
    if view is None and any(len(q) for q in hold):                    # upper row: a view that shows the loaded and the held faces
        mid = [m.tri.c[q[np.argmin(np.linalg.norm(m.tri.c[q] - m.tri.c[q].mean(0), axis=1))]] for q in hold if len(q)]
        d0 = _best_views(X0, tri, mid)[0]
    if top is None:
        fr = D['von_mises_MPa']['free'] if field == 'von Mises' else src['free']
        top = _nice(max(fr[0]['value'] if fr else V.max(), 1e-9))
    W, H = 1402, 847
    panels = []
    for kind, dr in (('load', d0), ('move', d0), ('s1', d1), ('s2', d2)):
        sc = Scene(W, H, dr, _up(dr), X0.mean(0), m.diag / 2)
        if kind == 'load':
            sc.add(X0, tri, normals=N, color=PART)
            sc.lines(m.X, seg)
            pts = [X0]
            for q in s.sup:
                kk = q['tri'][keep[q['tri']]]
                if len(kk):
                    _patch(sc, m, kk, SPRING if q['kind'] == 'spring' else HELD)
            L = 0.24 * m.diag
            for q in s.load:
                if q['case'] != case and not (case in res.model.combos and q['case'] in res.model.combos[case]):
                    continue
                if 'tri' in q and keep[q['tri']].any():
                    _patch(sc, m, q['tri'][keep[q['tri']]], PUSH)
                for vec, dbl in ((q['F'], False), (q.get('M', np.zeros(3)), True)):
                    if np.linalg.norm(vec) > 1e-9:
                        a = np.asarray(q['at'], float)
                        v = vec / np.linalg.norm(vec)
                        out = 1.0
                        # arrows that would sit inside the part start at its surface and point away from it
                        inside = ((a > X0.min(0) - 1e-6) & (a < X0.max(0) + 1e-6)).all()
                        tip = a if not inside else a + v * L if (a - X0.mean(0)) @ v > 0 else a
                        sc.arrow(tip, v, L, PUSH, dbl)
                        pts += [tip[None], (tip - v * L * (1.35 if dbl else 1) * out)[None], a[None]]
            sc.fit(np.vstack(pts))
        elif kind == 'move':
            sc.lines(m.X, seg, (.72, .72, .74), 1.2)
            sc.add(X1, tri, (np.linalg.norm(U, axis=1), MOVE, _nice(umax)), N)
            sc.lines(m.X + deform * s.u[c], seg, (.3, .3, .32), 1.2)
            sc.fit(np.vstack([X0, X1]))
        else:
            sc.add(X1, tri, (V, STRESS, top), N)
            sc.lines(m.X + deform * s.u[c], seg, (.35, .35, .38), 1.0)
            sc.fit(X1)
        im = sc.shot()
        marks = []
        if kind in ('s1', 's2'):
            for k, (z, q) in enumerate(spots):
                x = np.array(q['at'])
                j = int(np.argmin(np.linalg.norm(m.X - x, axis=1)))
                a, b, see = sc.spot(m.X[j] + deform * s.u[c][j])
                if see:
                    marks.append((a, b, k + 1, z))
        r_, u_ = np.cross(_up(dr), dr), 0
        r_ /= np.linalg.norm(r_)
        panels.append((im, marks, np.array([r_, np.cross(dr, r_)])))
        sc.close()
    # ---- page
    fig = plt.figure(figsize=(19.2, 11.6), dpi=100, facecolor='white')
    fig.text(0.012, 0.972, res.data['title'] + (f'   |   case: {case}' if len(s.cases) > 1 else '') + (f'   |   {body}' if body else ''), fontsize=19, va='center')
    fig.text(0.012, 0.944, 'Calculated with linear statics, not measured. ' + (note or ''), fontsize=11, color=SOFT, va='center')
    unit = 'MPa' if field == 'von Mises' else '% of allowed'
    heads = ['Loads and supports', f'Movement, drawn {deform:g} x larger', f'{"Von Mises stress" if field == "von Mises" else "Used strength, " + field} ({unit})', f'Same, from the other side ({unit})']
    x0, pw, ph = 0.012, 0.365, 0.365
    for k, (im, marks, axes) in enumerate(panels):
        px, py = x0 + (k % 2) * (pw + 0.008), 0.535 if k < 2 else 0.075
        ax = fig.add_axes([px, py, pw, ph])
        ax.imshow(im, interpolation='lanczos')
        ax.set_xticks([]), ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_color('#e2e2e2')
        ax.set_xlim(0, W), ax.set_ylim(H, 0)
        fig.text(px, py + ph + 0.008, heads[k], fontsize=13, va='bottom')
        if k != 1:
            _triad(ax, axes, W, H, im)
        put = []
        for a, b, no, z in marks:
            a, b = _place(a, b, put, W, H)
            put.append((a, b))
            ax.text(a, b, str(no), fontsize=10, ha='center', va='center', color='white' if z == 'free' else INK, zorder=5,
                    bbox=dict(boxstyle='circle,pad=0.25', fc=INK if z == 'free' else 'white', ec=INK, lw=1.2))
    _legend(fig, x0, 0.512, s, case, res)
    tm = _nice(umax)
    _bar(fig, [x0 + pw + 0.008, 0.508, pw, 0.012], MOVE, *((tm, 'mm') if tm >= 0.01 else (tm * 1000, '\u00b5m')), False)
    _bar(fig, [x0, 0.046, pw, 0.012], STRESS, top, unit, bool((V > top * 1.0001).any()))
    _table(fig, 0.765, res, D, case, spots, unit, field)
    fig.savefig(path, dpi=100)
    plt.close(fig)
    return path


def _place(a, b, put, W, H, r=56):
    """keeps number circles apart and inside the picture"""
    a, b = min(max(a, 28), W - 28), min(max(b, 28), H - 28)
    for k in range(60):
        if all(np.hypot(a - p, b - q) >= r for p, q in put):
            break
        t = k * 2.4
        a2, b2 = a + (10 + 3 * k) * np.cos(t), b + (10 + 3 * k) * np.sin(t)
        if 28 < a2 < W - 28 and 28 < b2 < H - 28 and all(np.hypot(a2 - p, b2 - q) >= r for p, q in put):
            return a2, b2
    return a, b


def _triad(ax, axes, W, H, im):
    """directions x, y, z in the emptiest corner"""
    c = [(95.0, H - 95.0), (W - 95.0, H - 95.0), (95.0, 95.0), (W - 95.0, 95.0)]
    full = [(im[int(b) - 85:int(b) + 85, int(a) - 85:int(a) + 85] < 250).any(2).mean() for a, b in c]
    o, L = np.array(c[int(np.argmin(np.array(full) + 1e-3 * np.arange(4)))]), 58
    for i, n in enumerate('xyz'):
        v = axes[:, i] * (1, -1)
        if np.linalg.norm(v) < 0.12:
            continue
        e = o + v * L
        ax.annotate('', e, o, arrowprops=dict(arrowstyle='-|>', color=SOFT, lw=1.3, mutation_scale=9, shrinkA=0, shrinkB=0))
        t = o + v * L + v / np.linalg.norm(v) * 20
        ax.text(*t, n, fontsize=11, ha='center', va='center', color=SOFT)


def _patch(sc, m, k, color):
    F = m.F[k]
    X = m.X[F].reshape(-1, 3) + np.repeat(m.tri.n[k], 6, 0) * m.diag * 0.0015
    ix = np.arange(6 * len(F)).reshape(-1, 6)
    sc.add(X, np.vstack([ix[:, [0, 3, 5]], ix[:, [3, 1, 4]], ix[:, [5, 4, 2]], ix[:, [3, 4, 5]]]), color=color)


def _legend(fig, x, y, s, case, res):
    items = []
    if any(q['kind'] != 'spring' for q in s.sup):
        items.append((HELD, 'held'))
    if any(q['kind'] == 'spring' for q in s.sup):
        items.append((SPRING, 'held by springs'))
    items.append((PUSH, 'loaded (double arrow = moment)' if any(np.linalg.norm(q.get('M', 0)) > 0 for q in s.load) else 'loaded'))
    for c, t in items:
        fig.patches.append(plt.Rectangle((x, y - 0.006), 0.009, 0.013, transform=fig.transFigure, fc=c, ec='none'))
        q = fig.text(x + 0.012, y, t, fontsize=11, color=SOFT, va='center')
        x += 0.026 + q.get_window_extent(fig.canvas.get_renderer()).width / fig.bbox.width


def _bar(fig, box, cmap, top, unit, over):
    x, y, w, h = box
    ax = fig.add_axes([x + 0.03, y, w - 0.15, h])
    ax.imshow(np.linspace(0, 1, 256)[None], aspect='auto', cmap=cmap, extent=(0, top, 0, 1))
    ax.set_yticks([])
    t = np.linspace(0, top, 6)
    ax.set_xticks(t)
    ax.set_xticklabels([f'{q:.3g}' for q in t], fontsize=10.5, color=SOFT)
    ax.tick_params(length=3, color=RULE, pad=2)
    for sp in ax.spines.values():
        sp.set_color(RULE)
    fig.text(x + w - 0.114, y + h / 2, unit, fontsize=11, va='center', color=SOFT)
    if over:
        fig.patches.append(plt.Rectangle((x + w - 0.082, y), 0.009, h, transform=fig.transFigure, fc=OVER, ec='none'))
        fig.text(x + w - 0.070, y + h / 2, 'above the scale', fontsize=11, va='center', color=SOFT)


def _table(fig, x, res, D, case, spots, unit, field):
    import textwrap
    y = 0.908
    v, d = D['verdict'], res.data

    def line(t, size=11.5, color=INK, dy=0.0235, wt='normal'):
        nonlocal y
        for q in textwrap.wrap(t, int(46 * 11.5 / size)) or ['']:
            fig.text(x, y, q, fontsize=size, color=color, va='top', fontweight=wt)
            y -= dy

    def pair(a, b, color=INK):
        nonlocal y
        fig.text(x, y, a, fontsize=11.5, color=SOFT, va='top')
        fig.text(0.990, y, b, fontsize=11.5, color=color, va='top', ha='right')
        y -= 0.0235
    if v:
        look = v['ok'] and 'look_at' in v
        line(('Check by hand' if look else 'Not sure' if v['ok'] and not v.get('mesh_ok', True) else 'Holds' if v['ok'] else 'TOO WEAK') + f": margin {v['margin']:g}", 18, INK if v['ok'] else '#c22f30', 0.038)
        line(f"{v['found_MPa']:.3g} MPa found, {v['allowed_MPa']:g} MPa allowed ({v['judged_by']})", color=SOFT)
        if v['judged_by'] != 'von Mises':
            line('at x {:.1f}  y {:.1f}  z {:.1f}'.format(*v['at']), color=SOFT)
        if 'look_at' in v:
            line('The margin leaves out places next to supports and sharp corners. ' + v['look_at'].split(':')[0], color='#c22f30')
        if 'mesh_ok' not in v:
            line('Only one mesh was calculated, so the stress is not checked for the mesh', color='#c22f30')
        if not v.get('mesh_ok', True):
            line(f"Mesh not fine enough: {v['mesh_change_percent']:+.1f} % between the last two meshes", color='#c22f30')
        y -= 0.008
    for n, b in list(d['bodies'].items())[:4]:
        m = b['material']
        line(f"{n}: {m['name']}, {b['mass_g']:g} g" + (', layers checked' if 'E_across_layers' in m else ''), color=SOFT)
    y -= 0.010
    line(f"Largest values ({unit})", 13, dy=0.029)
    for z, t in (('free', None), ('support', 'Next to supports, depends on the mesh'), ('corner', 'Sharp inside corners, depend on the mesh')):
        g = [(k + 1, q) for k, (zz, q) in enumerate(spots) if zz == z]
        if g and t:
            line(t, 10.5, SOFT, 0.0225)
        for no, q in g:
            fig.text(x + 0.008, y - 0.0085, str(no), fontsize=9.5, ha='center', va='center', color='white' if z == 'free' else INK, bbox=dict(boxstyle='circle,pad=0.25', fc=INK if z == 'free' else 'white', ec=INK, lw=1.1))
            fig.text(x + 0.022, y, f"{q['value']:.3g}", fontsize=11.5, va='top')
            fig.text(0.990, y, 'x {:.1f}  y {:.1f}  z {:.1f}'.format(*q['at']), fontsize=10.5, va='top', ha='right', color=SOFT)
            y -= 0.0275
    y -= 0.008
    line('Movement and stiffness', 13, dy=0.029)
    pair('largest movement', f"{D['largest_displacement_mm']['value']:.3g} mm")
    for n, q in list(D['stiffness'].items())[:4]:
        pair(_cut(n, 24), _much(q))
    for n, q in list(D['probes'].items())[:5]:
        pair(_cut(n, 20), f"{q['u_total_mm']:.3g} mm, {q.get('von_mises_MPa', q.get('von_mises_max_MPa')):.3g} MPa")
    c = D.get('convergence', {})
    y -= 0.010
    line('Check', 13, dy=0.029)
    if 'mesh_change_percent' in v:
        pair('stress, finer mesh', f"{v['mesh_change_percent']:+.1f} %")
        pair('movement, finer mesh', f"{c['largest displacement']['change_percent']:+.2f} %")
    pair('forces out of balance', f"{D['reactions']['rest_N']:.1g} N")
    pair('elements', f"{d['meshes'][-1]['elements']:,}".replace(',', ' '))
    for w in d['warnings'][:3]:
        if y > 0.07 and (not w.startswith('case ') or w.startswith(f'case {case}')):
            line('! ' + (w if len(w) < 190 else w[:186] + ' ...'), 10.5, '#8a4b00', 0.0215)


def _much(q):
    if 'moves_mm' in q:
        return f"{q['N_per_mm']:.4g} N/mm" if q['N_per_mm'] else f"{q['moves_mm']:.3g} mm"
    return f"{q['Nm_per_deg']:.4g} N m/deg" if q['Nm_per_deg'] else f"{q['turns_deg']:.3g} deg"


def _cut(t, n):
    return t if len(t) <= n else t[:n - 1] + '.'
