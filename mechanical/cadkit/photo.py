"""Photo-like pictures of a gripper table, rendered with Blender's Cycles engine.

    python photo.py rail out.png [view] [open=70] [show=Spine*] [hide=Cover*,Front*] [explode=1.0] [cut=y<0] [w=1800] [h=1350] [samples=96] [ground=1] [zoom=1.0] [bg=eceef1 | none]
    view: iso (default) isoback front back left right low high  or a direction ax,ay,az from which the camera looks

Needs a second Python (3.13) with Blender's package, because it does not run in the CAD Python:
    uv venv --python 3.13 .venv-blender ; uv pip install --python .venv-blender/Scripts/python.exe bpy numpy
and its path in the environment variable BPY_PYTHON (or bpy=<path> on the command line).
Several pictures of one gripper are faster in one call: python photo.py rail a.png iso open=0 , b.png front open=140
"""
import fnmatch
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import asm                                                             # noqa: E402


def cut_mesh(v, t, cut):
    import trimesh
    k, s, c = re.match(r'([xyz])([<>])(-?[\d.]+)', cut).groups()
    n = np.zeros(3); n['xyz'.index(k)] = 1 if s == '>' else -1
    o = np.zeros(3); o['xyz'.index(k)] = float(c)
    d = (v - o) @ n
    if (d >= 0).all():
        return v, t
    if (d <= 0).all():
        return None
    m = trimesh.Trimesh(v, t, process=True)
    try:
        q = trimesh.intersections.slice_mesh_plane(m, n, o, cap=m.is_watertight)
    except Exception:
        q = trimesh.intersections.slice_mesh_plane(m, n, o, cap=False)
    return (np.asarray(q.vertices), np.asarray(q.faces)) if len(q.faces) else None


def collect(A, folder, k, view='iso', open=0, show=None, hide=None, explode=0, cut=None, **opt):
    sel = lambda n, pat: any(fnmatch.fnmatch(n, q.strip()) for q in pat.split(','))
    ax = getattr(A.T, 'explode', None)
    arr, items = {}, []
    for i, g, part, f, step in A.place(float(open)):
        if (show and not sel(part, show)) or (hide and sel(part, hide)):
            continue
        v, t = A.world_mesh(part, f)
        if float(explode):
            v = v + (np.array(ax(g, part, f, step)) if ax else np.array(f[0]) * 0.6) * float(explode)
        if cut:
            q = cut_mesh(v, t, cut)
            if q is None:
                continue
            v, t = q
        arr[f'v{len(items)}'], arr[f't{len(items)}'] = v.astype(np.float32), t.astype(np.int32)
        d = A.T.PARTS[part]
        items.append(dict(name=part, mat=d.get('mat') or '', kind=d.get('kind'), col=A.colour(part), own='col' in d))
    npz = os.path.join(folder, f'scene{k}.npz')
    np.savez(npz, **arr)
    return dict(npz=npz, items=items, view=view, **opt)


def main(a):
    name, rest = a[0], a[1:]
    A = asm.Asm(name)
    bpy = os.environ.get('BPY_PYTHON', '')
    jobs, cur = [], []
    for q in rest + [',']:
        if q == ',':
            if cur:
                jobs.append(cur)
            cur = []
        else:
            cur.append(q)
    with tempfile.TemporaryDirectory() as tmp:
        out = []
        for k, j in enumerate(jobs):
            kw = {q[:3]: q[4:] for q in j if q.startswith('cut=')} | dict(q.split('=', 1) for q in j if '=' in q and not q.startswith('cut='))
            pos = [q for q in j if '=' not in q and not re.match(r'^-?[\d.]+,-?[\d.]+,-?[\d.]+$', q)]
            vec = [q for q in j if re.match(r'^-?[\d.]+,-?[\d.]+,-?[\d.]+$', q)]
            bpy = kw.pop('bpy', bpy)
            view = vec[0] if vec else (pos[1] if len(pos) > 1 else 'iso')
            out.append(collect(A, tmp, k, view=view, path=os.path.abspath(pos[0]), **kw))
        cfg = os.path.join(tmp, 'jobs.json')
        with open(cfg, 'w', encoding='utf8') as h:
            json.dump(out, h)
        if not bpy:
            sys.exit('Set BPY_PYTHON to the Python that has bpy (see the header).')
        r = subprocess.run([bpy, os.path.join(HERE, 'photo_blender.py'), cfg], capture_output=True, text=True, encoding='utf8', errors='replace')
        print('\n'.join(q for q in r.stdout.splitlines() if q.startswith('PHOTO')))
        if r.returncode:
            print(r.stdout[-1500:], r.stderr[-3000:])
            return r.returncode
        from PIL import Image
        for j in out:
            bg = str(j.get('bg', 'eceef1'))
            if bg != 'none':
                im = Image.open(j['path']).convert('RGBA')
                top, low = np.array([int(bg[i:i + 2], 16) for i in (0, 2, 4)], float), .93
                ramp = np.linspace(1, low, im.height)[:, None, None] * top[None, None, :]
                back = np.broadcast_to(ramp, (im.height, im.width, 3)).astype(np.uint8)
                back = Image.fromarray(back.copy()).convert('RGBA')
                Image.alpha_composite(back, im).convert('RGB').save(j['path'], optimize=True)
        return 0


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1:]))
