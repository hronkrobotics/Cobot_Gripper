"""The robot films of the website: a simulated run in MuJoCo, drawn with the real CAD in Blender.

    python dev/tools/hero_film.py run                        simulates one run (seed 2, shallow bin) and saves the pose of every body. movie=tubes with every
                                                         command: the other film, OLGA Iris and the standing tubes
    python dev/tools/hero_film.py frames                     renders the frames (about 520 at 1920 x 1080), goes on where it stopped
    python dev/tools/hero_film.py frames at=2.6,11.0         only these seconds of the film, to look at them
    python dev/tools/hero_film.py film                       frames to dev/site/video/picking.mp4, picking_small.mp4 and dev/site/img/picking.webp
    python dev/tools/hero_film.py stills [name] [quick=1]    render_on_robot, render_link_bin and render_rail_tray for the site (simulates OLGA Rail on
                                                         the tray first), render_iris_tubes, pick_grip and pick_carry for the report

Words after the command: work=<folder for the replays and the frames>, sim=<another dev/simulation/mujoco folder>, cad=<another mechanical folder>.
Needs the Python of the simulation (dev/simulation/mujoco/requirements.txt), the Python of the CAD kit, imageio-ffmpeg, and BPY_PYTHON for
the frames (see mechanical/cadkit/photo.py). First make the simulated hands fit the CAD: python dev/simulation/mujoco/from_cad.py link   and rail, iris

The poses come from the simulation and nothing else: the film runs in real time and no pose is changed by hand. The simulation draws the
hand with coarse meshes, here every part of the CAD sits on the same moving body with its real mesh."""
import json
import math
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FPS, W, H, FADE = 30, 1920, 1080, 20                                    # FADE: frames in which the end runs into the start
SITE, FIG = os.path.join(ROOT, 'dev', 'site'), os.path.join(ROOT, 'docs', 'report', 'fig')

# camera: look at (m, cell frame), distance (m), azimuth, elevation (deg), vertical field of view (deg). 'tool' = look at the fingertips, smoothed
#         start s, end s, camera at the start, camera at the end
#         The seconds belong to the run of the film. When the simulation has changed, 'run' prints the new times of the picks: put them here
# files: name, width, height, quality, limit in MB
FILMS = {
    'picking': dict(run=('link', 'shallow', 2), files=[('picking.mp4', W, H, 20, 6), ('picking_small.mp4', 960, 540, 22, 2)],
                    shots=[(0.0, 5.67, ((.34, .24, .95), 1.62, 130, -17, 30), ((.39, .26, .92), 1.25, 122, -20, 30)),
                           (5.67, 12.79, (('tool', 0, 0, .055), .62, 112, -24, 30), (('tool', 0, 0, .055), .66, 138, -22, 30)),
                           (12.79, 19.4, ((.40, .28, .90), 1.10, 146, -25, 30), ((.34, .24, .95), 1.62, 130, -17, 30))]),
    'tubes': dict(run=('iris', 'tubes', 100), files=[('tubes.mp4', 1280, 720, 21, 3)],
                  shots=[(26.4, 39.4, ((.41, .30, .85), .88, 126, -28, 30), ((.43, .33, .85), .82, 118, -30, 30))]),
}
LEAVE_OUT = ('laptop', 'screen')                                         # things of the cell that only stand in the way of the picture. The pole behind the bed goes too
# single pictures: hand, what the parts lie in, seed, second, camera, size
STILLS = {'render_on_robot': ('link', 'shallow', 2, 13.45, (('tool', 0, -.05, .155), 1.05, 138, -18, 30), (1600, 1200)),
          'render_link_bin': ('link', 'shallow', 2, 9.75, (('tool', 0, 0, .05), .62, 116, -22, 30), (1600, 1200)),
          'render_rail_tray': ('rail', 'tray', 3, 13.35, (('tool', .024, .006, .016), .44, 116, -30, 30), (1600, 1200)),
          'render_iris_tubes': ('iris', 'tubes', 100, 9.0, (('tool', .01, .02, .035), .56, 118, -28, 30), (1600, 1200))}
REPORT = {'pick_grip': 9.0, 'pick_carry': 11.35}                          # frames of the film for the report, seconds
ALSO = {'render_iris_tubes': 'tubes_setup.jpg'}                           # a still that the report shows too


# ---- simulate, and collect meshes and poses ----------------------------------------------------------------------
def words(a):
    k = dict(q.split('=', 1) for q in a if '=' in q)
    k['names'], k['rest'] = [q for q in a if '=' not in q], [q for q in a if '=' in q]
    k.setdefault('work', os.path.join(tempfile.gettempdir(), 'olga_hero_film'))
    k.setdefault('sim', os.path.join(ROOT, 'dev', 'simulation', 'mujoco'))
    k.setdefault('cad', os.path.join(ROOT, 'mechanical'))
    k.setdefault('movie', 'picking')
    if k['movie'] != 'picking':                                        # every film has a folder of its own
        k['work'] = os.path.join(k['work'], k['movie'])
    os.makedirs(k['work'], exist_ok=True)
    return k


def folder(k, hand, bin_):
    f = os.path.join(k['work'], f'{hand}_{bin_}')
    os.makedirs(f, exist_ok=True)
    return f


def run(k, *of):
    """one run, saved 60 times a second"""
    from pathlib import Path
    hand, bin_, seed = of or FILMS[k['movie']]['run']
    sys.path.insert(0, k['sim'])
    if bin_ == 'tubes':                                                # test 4 with the standing tubes, 25 mm between them, the camera up to 6 mm wrong
        import tubes
        for r in tubes.table(hand, seed, record_hz=60, save=os.path.join(folder(k, hand, bin_), f'replay_seed{seed:03d}.npz'), verbose=True):
            print('  ' + ', '.join(f'{a} {r[a]:.2f}' if isinstance(r[a], float) else f'{a} {r[a]}' for a in ('tube', 'D', 'state', 'beside_mark_mm', 'camera_off_mm', 'time_s')))
        return
    import common
    import pick_place
    common.select(hand, bin_)
    S, picks = pick_place.run(seed, save=Path(folder(k, hand, bin_)), record_hz=60)
    print(f"seed {S['seed']}: {S['good']} of {S['parts']} parts moved in {S['time_s']} s")
    for p in picks[:8]:
        print(f"  {p['part']:8} {p['result']:4} start {p['t_start']:.2f}  lift {p['lift_t']:.2f}  end {p['t_end']:.2f}")


def collect(k, times, out=None, *of):
    """scene.npz and scene.json in the folder out: every visible mesh in the frame of its body, and the pose of every body at the given seconds"""
    import mujoco
    import numpy as np
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    sys.path.insert(0, k['sim'])
    sys.path.insert(0, os.path.join(k['cad'], 'cadkit'))
    import asm
    import common
    from frames import matrix4
    hand, bin_, seed = of or FILMS[k['movie']]['run']
    marks = []
    if bin_ == 'tubes':
        import tubes
        common.select(hand, 'shallow')
        scene_model, _, _ = tubes.table_parts()
        m, info = scene_model.compile_scene(seed, parts=tubes.make_tubes(seed), table=tubes.CELL)
        marks = [(x / 1000, y / 1000, info['bins']['target'][2]) for x, y in tubes.MARKS]
    else:
        from scene_model import compile_scene
        common.select(hand, bin_)
        m, _ = compile_scene(seed)
    J = common.load(hand)
    d = mujoco.MjData(m)
    z = np.load(os.path.join(folder(k, hand, bin_), f'replay_seed{seed:03d}.npz'))
    qt, qp = z['t'], z['qpos']
    arr, items = {}, []

    def add(v, t, name, body, mat, T):
        arr[f'v{len(items)}'], arr[f't{len(items)}'] = np.asarray(v, np.float32), np.asarray(t, np.int32)
        items.append(dict(name=name, body=body, T=np.asarray(T).tolist(), **mat))
    group = {m.body(('grip_base' if g == J['fixed'] else g)).id: g for g in J['bodies']}
    for i in range(m.ngeom):
        if m.geom_group[i] not in (0, 1, 2) or m.geom_bodyid[i] in group or m.geom_rgba[i, 3] == 0:
            continue
        typ, s, mt = m.geom_type[i], m.geom_size[i], m.geom_matid[i]
        if typ == mujoco.mjtGeom.mjGEOM_PLANE:
            continue
        if typ == mujoco.mjtGeom.mjGEOM_MESH:
            q = m.geom_dataid[i]
            v = m.mesh_vert[m.mesh_vertadr[q]:m.mesh_vertadr[q] + m.mesh_vertnum[q]]
            t = m.mesh_face[m.mesh_faceadr[q]:m.mesh_faceadr[q] + m.mesh_facenum[q]]
            v, inv = np.unique(v.round(6), axis=0, return_inverse=True)
            t = inv.reshape(-1)[t]
            t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
        elif typ == mujoco.mjtGeom.mjGEOM_BOX:
            v = np.array([[x, y, w] for x in (-1, 1) for y in (-1, 1) for w in (-1, 1)]) * s
            t = np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]])
        else:
            continue
        T, R = np.eye(4), np.zeros(9)
        mujoco.mju_quat2Mat(R, m.geom_quat[i])
        T[:3, :3], T[:3, 3] = R.reshape(3, 3), m.geom_pos[i]
        name = m.material(mt).name if mt >= 0 else ''
        if name in LEAVE_OUT:
            continue
        if m.geom_bodyid[i] == 0 and typ == mujoco.mjtGeom.mjGEOM_MESH:     # the pole: every loose piece of the cell that ends more than 0.2 m over the bed. The keys of the laptop: loose pieces on its shelf
            n, lab = connected_components(coo_matrix((np.ones(2 * len(t)), (t[:, [0, 1]].ravel(), t[:, [1, 2]].ravel())), shape=(len(v), len(v))), directed=False)
            vw = v @ T[:3, :3].T + T[:3, 3]
            top, low, x0 = np.full(n, -9.), np.full(n, 9.), np.full(n, 9.)
            np.maximum.at(top, lab, vw[:, 2]); np.minimum.at(low, lab, vw[:, 2]); np.minimum.at(x0, lab, vw[:, 0])
            drop = (top > .96) | ((low > .752) & (x0 > 1.0))
            t = t[~drop[lab[t[:, 0]]]]
            if not len(t):
                continue
        col = (m.mat_rgba[mt] if mt >= 0 else m.geom_rgba[i])[:3]
        add(v, t, name or f'geom{i}', int(m.geom_bodyid[i]), dict(rgb=col.tolist(), metal=float(max(0, m.mat_metallic[mt])), rough=float(m.mat_roughness[mt]) if m.mat_roughness[mt] >= 0 else .5, box=bool(typ == mujoco.mjtGeom.mjGEOM_BOX)), T)

    for x, y, z_ in marks:                                             # where the tubes have to stand: a cross on the table
        for a, b in ((.040, .0009), (.0009, .040)):
            add([[x - a, y - b, z_ + .0004], [x + a, y - b, z_ + .0004], [x + a, y + b, z_ + .0004], [x - a, y + b, z_ + .0004]], [[0, 1, 2], [0, 2, 3]], 'mark', 0, dict(rgb=[.10, .12, .15], metal=0., rough=.8), np.eye(4))

    # the hand: every part of the CAD on the body of the simulation it belongs to
    A = asm.Asm(os.path.join(k['cad'], hand))
    first = A.T.OPENINGS[0]                                            # the bodies of the simulation have their frames where the closed hand has them
    into = lambda g: g if g in J['bodies'] else None
    ids = {g: b for b, g in group.items()}
    spring = {}
    for _, g, part, f, _ in [(0, c[0], c[1], c[2], 0) for c in A.T.CH]:
        v, t = A.mesh(part)
        q = A.T.PARTS[part]
        mat = dict(mat=q.get('mat') or '', col=A.colour(part), own='col' in q)
        F = np.array(matrix4(f), float)
        if into(g):
            T = np.array(matrix4(A.T.groups(first)[g]), float) @ F
            T[:3] /= 1000
            T[:3, 3] -= np.array(J['bodies'][g]['origin']) / 1000
            add(v, t, part, ids[g], mat, T)
        else:                                                          # springs change their length with the opening
            spring.setdefault(g, m.nbody + len(spring))
            F[:3] /= 1000
            add(v, t, part, spring[g], mat, F)


    def holds(g):                                                      # the group a spring sits on
        q = ('out' if g.startswith('sprB') else 'in') + g[-1]
        return q if q in J['bodies'] else J['fixed']
    x, quat = [], []
    grid = np.array(J['opening'], float)
    tool = []
    motor, curve = m.joint('motor').qposadr[0], np.radians(J['bodies'][J['motor']]['joint']['curve'])
    for tt in times:
        a = np.interp(tt, qt, np.arange(len(qt)))
        i, u = int(a), a % 1
        j = min(i + 1, len(qt) - 1)
        q0, q1 = qp[i], qp[j].copy()
        for n in range(m.njnt):                                        # the short way round between two quaternions
            if m.jnt_type[n] == mujoco.mjtJoint.mjJNT_FREE:
                p = m.jnt_qposadr[n] + 3
                if q0[p:p + 4] @ q1[p:p + 4] < 0:
                    q1[p:p + 4] *= -1
        d.qpos[:] = q0 * (1 - u) + q1 * u
        mujoco.mj_normalizeQuat(m, d.qpos)
        mujoco.mj_forward(m, d)
        P = np.tile(np.eye(4), (m.nbody + len(spring), 1, 1))
        P[:m.nbody, :3, :3], P[:m.nbody, :3, 3] = d.xmat.reshape(-1, 3, 3), d.xpos
        G = A.T.groups(float(np.interp(d.qpos[motor], curve, grid)))
        for g, n in spring.items():
            b = holds(g)
            M, N = np.array(matrix4(G[g]), float), np.array(matrix4(G[b]), float)
            R = N0(A, matrix4, b) @ np.linalg.inv(N) @ M               # spring in the frame of its arm. This frame is the one of the closed hand, where the arms already lean
            R[:3, 3] = (R[:3, 3] - np.array(J['bodies'][b]['origin'])) / 1000
            P[n] = P[ids[b]] @ R
        x.append(P)
        tool.append(d.site('tcp').xpos.copy())
    arr['pose'], arr['tool'], arr['times'] = np.array(x, np.float32), np.array(tool), np.array(times)
    move = (np.abs(np.diff(arr['pose'], axis=0)).max((0, 2, 3)) > 1e-6) if len(times) > 1 else np.ones(m.nbody + len(spring), bool)
    out = out or k['work']
    np.savez(os.path.join(out, 'scene.npz'), **arr)
    json.dump(dict(items=items, move=move.tolist()), open(os.path.join(out, 'scene.json'), 'w'))
    print(f'{len(items)} meshes, {sum(len(arr[f"t{i}"]) for i in range(len(items)))} triangles, {len(times)} poses')


def N0(A, matrix4, b, keep={}):
    """place of a moving group with the hand closed (mm)"""
    import numpy as np
    if b not in keep:
        keep[b] = np.array(matrix4(A.T.groups(A.T.OPENINGS[0])[b]), float)
    return keep[b]


def film_times(k):
    """second and shot of every frame"""
    out, shots = [], FILMS[k['movie']]['shots']
    for n in range(int(round(shots[0][0] * FPS)), int(round(shots[-1][1] * FPS)) + 1):
        s = n / FPS
        i = max(j for j, q in enumerate(shots) if s >= q[0] - 1e-9)
        out.append((s, i))
    return out


def cameras(k, times, idx):
    """[place, look at, field of view] of every frame"""
    import numpy as np
    z = np.load(os.path.join(k['work'], 'scene.npz'))
    qt, tool = z['times'], z['tool']
    if len(qt) > 30:                                                   # calm path: the camera follows a smoothed tool
        w = np.hanning(int(1.5 * FPS) | 1)
        n = len(w) // 2
        tool = np.stack([np.convolve(np.pad(tool[:, c], n, mode='edge'), w / w.sum(), 'valid') for c in range(3)], 1)
    out = []
    for s, i in zip(times, idx):
        t0, t1, a, b = FILMS[k['movie']]['shots'][i]
        u = min(1, max(0, (s - t0) / (t1 - t0)))
        u = u * u * (3 - 2 * u) if i != 1 else u

        def at(c):
            if c[0][0] == 'tool':
                return np.array([np.interp(s, qt, tool[:, e]) for e in range(3)]) + c[0][1:]
            return np.array(c[0], float)
        look = at(a) * (1 - u) + at(b) * u
        r, az, el, fov = (a[q] * (1 - u) + b[q] * u for q in (1, 2, 3, 4))
        out.append(dict(eye=eye(look, r, az, el), look=look.tolist(), fov=fov, shot=i, focus=float(r)))
    return out


def frames(k):
    all_ = film_times(k)
    if 'at' in k:
        want = [float(q) for q in k['at'].split(',')]
        all_ = [min(all_, key=lambda q: abs(q[0] - w)) for w in want]
    times, idx = [q[0] for q in all_], [q[1] for q in all_]
    if 'at' in k:                                                      # the smoothed camera needs the whole path
        collect(k, [q[0] for q in film_times(k)])
    elif not os.path.exists(os.path.join(k['work'], 'scene.json')) or 'fresh' in k:
        collect(k, times)
    n0 = round(film_times(k)[0][0] * FPS)                                # a film may begin in the middle of a run: its first frame is frame 0
    cam = cameras(k, [q[0] for q in film_times(k)], [q[1] for q in film_times(k)])
    job = dict(work=k['work'], cad=k['cad'], cam=cam, only=[round(t * FPS) - n0 for t in times] if 'at' in k else None, w=int(k.get('w', W)), h=int(k.get('h', H)), samples=int(k.get('samples', 48)))
    blender(job)


def eye(look, r, az, el):
    """where the camera stands"""
    az, el = math.radians(az), math.radians(el)
    return [look[0] - r * math.cos(el) * math.cos(az), look[1] - r * math.cos(el) * math.sin(az), look[2] - r * math.sin(el)]


def stills(k):
    """single pictures out of the runs, one after the other"""
    import numpy as np
    from PIL import Image
    from renders import webp
    names = [q for q in k['names'] if q in STILLS] or ([] if k['names'] else list(STILLS))
    for n in names:
        hand, bin_, seed, t, (at, r, az, el, fov), (w, h) = STILLS[n]
        if len(names) > 1:                                             # table.py of two hands have the same name: one process each
            subprocess.call([sys.executable, os.path.abspath(__file__), 'stills', n, *k['rest']])
            continue
        if 't' in k:
            t = float(k['t'])
        if not os.path.exists(os.path.join(folder(k, hand, bin_), f'replay_seed{seed:03d}.npz')):
            run(k, hand, bin_, seed)
        out = os.path.join(k['work'], n)
        os.makedirs(out, exist_ok=True)
        collect(k, [t], out, hand, bin_, seed)
        tool = np.load(os.path.join(out, 'scene.npz'))['tool'][0]
        look = (tool + at[1:] if at[0] == 'tool' else np.array(at, float)).tolist()
        quick = 'quick' in k
        blender(dict(work=out, cad=k['cad'], cam=[dict(eye=eye(look, r, az, el), look=look, fov=fov, shot=0, focus=r)], only=[0], w=w // (2 if quick else 1), h=h // (2 if quick else 1), samples=32 if quick else 256))
        if not quick:
            pic = Image.open(os.path.join(out, 'look', 'f0000.png')).convert('RGB')
            webp(pic, n)
            if n in ALSO:
                pic.save(os.path.join(FIG, ALSO[n]), quality=90, optimize=True)
    if not k['names'] or 'report' in k['names']:
        os.makedirs(FIG, exist_ok=True)
        for n, t in REPORT.items():
            Image.open(os.path.join(k['work'], 'frames', f'f{round(t * FPS):04d}.png')).convert('RGB').save(os.path.join(FIG, n + '.jpg'), quality=90, optimize=True)
            print(n + '.jpg')


def film(k):
    """the frames to two films and the first picture. The last FADE frames run into the start, so that the loop has no jump"""
    import imageio_ffmpeg
    from PIL import Image
    d, files = os.path.join(k['work'], 'frames'), FILMS[k['movie']]['files']
    n = len(film_times(k))
    pic = lambda i: Image.open(os.path.join(d, f'f{i:04d}.png')).convert('RGB')
    os.makedirs(os.path.join(SITE, 'video'), exist_ok=True)
    jobs = [(f, w, h, k.get('crf', str(q)) if not i else k.get('crf_small', str(q)), mb) for i, (f, w, h, q, mb) in enumerate(files)]
    enc = [subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-an', '-vf', f'scale={w}:{h}:flags=lanczos:out_color_matrix=bt709',
                             '-c:v', 'libx264', '-preset', 'slow', '-crf', crf, '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', '-map_metadata', '-1',
                             '-threads', '4', os.path.join(SITE, 'video', f)], stdin=subprocess.PIPE) for f, w, h, crf, _ in jobs]
    first = [pic(i) for i in range(FADE)]
    for i in range(FADE, n):                                           # starts after the fade: frame 0 to FADE - 1 are the end of the film
        u = (i - (n - FADE) + 1) / (FADE + 1)
        im = pic(i) if u <= 0 else Image.blend(pic(i), first[i - (n - FADE)], u)
        for e in enc:
            e.stdin.write(im.tobytes())
    for e, (f, w, h, _, limit) in zip(enc, jobs):
        e.stdin.close()
        e.wait()
        mb = os.path.getsize(os.path.join(SITE, 'video', f)) / 1e6
        print(f'{f}: {w} x {h}, {(n - FADE) / FPS:.1f} s, {mb:.2f} MB' + ('' if mb < limit else f'  TOO BIG, limit {limit} MB: use a higher crf'))
    from renders import webp
    webp(pic(FADE), k['movie'])


def blender(job):
    f = os.path.join(job['work'], 'job.json')
    json.dump(job, open(f, 'w'))
    bpy = os.environ.get('BPY_PYTHON') or sys.exit('Set BPY_PYTHON to the Python that has bpy (see mechanical/cadkit/photo.py).')
    r = subprocess.run([bpy, os.path.abspath(__file__), '--blender', f], stdin=subprocess.DEVNULL)
    if r.returncode:
        sys.exit(r.returncode)


# ---- inside Blender ------------------------------------------------------------------------------------------------
def draw(jobfile):
    import time
    import bpy
    import numpy as np
    from mathutils import Matrix, Vector
    job = json.load(open(jobfile))
    none = os.path.join(job['work'], 'none.json')
    open(none, 'w').write('[]')
    sys.argv[1:] = [none]                                              # photo_blender.py draws a list of jobs when it is loaded: an empty one
    sys.path.insert(0, os.path.join(job['cad'], 'cadkit'))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import photo_blender as pb
    sc = bpy.context.scene
    z = np.load(os.path.join(job['work'], 'scene.npz'))
    I = json.load(open(os.path.join(job['work'], 'scene.json')))
    pose = z['pose']

    def plain(it):
        key = 'sim_' + it['name']
        if key in bpy.data.materials:
            return bpy.data.materials[key]
        m = bpy.data.materials.new(key)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        b.inputs['Base Color'].default_value = (*(q ** 2.2 for q in it['rgb']), 1)
        b.inputs['Metallic'].default_value = it['metal']
        b.inputs['Roughness'].default_value = max(.28, it['rough'])
        return m
    frame = {}
    for i, it in enumerate(I['items']):
        v, t = z[f'v{i}'], z[f't{i}']
        me = bpy.data.meshes.new(it['name'])
        me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel())
        me.loops.add(3 * len(t)); me.loops.foreach_set('vertex_index', t.ravel())
        me.polygons.add(len(t)); me.polygons.foreach_set('loop_start', np.arange(0, 3 * len(t), 3, dtype=np.int32))
        me.update(calc_edges=True)
        me.materials.append(pb.material(it['mat'], tuple(it['col']), it['own']) if 'mat' in it else plain(it))
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(28))
        ob = bpy.data.objects.new(it['name'], me)
        sc.collection.objects.link(ob)
        if it.get('box'):
            w = ob.modifiers.new('edge', 'BEVEL')
            w.width, w.segments = min(.0008, min(ob.dimensions) / 8 if min(ob.dimensions) > 0 else .0008), 2
        n = it['body']
        if n not in frame:
            e = frame[n] = bpy.data.objects.new(f'body{n}', None)
            e.rotation_mode = 'QUATERNION'
            sc.collection.objects.link(e)
        ob.parent = frame[n]
        ob.matrix_basis = Matrix(it['T'])
    for m in bpy.data.materials:                                       # the print texture is made for still pictures, calmer here
        for n in m.node_tree.nodes if m.node_tree else ():
            if n.type == 'BUMP':
                n.inputs['Strength'].default_value *= .35
    # poses of all frames as key frames, so that fast parts get motion blur
    for n, e in frame.items():
        last = None
        for f in range(len(pose)) if I['move'][n] else (0,):
            p, q, s = Matrix(pose[f, n].tolist()).decompose()
            if last is not None and q.dot(last) < 0:
                q.negate()
            last = q.copy()
            e.location, e.rotation_quaternion, e.scale = p, q, s
            for c in ('location', 'rotation_quaternion', 'scale'):
                e.keyframe_insert(c, frame=f)
    cd = bpy.data.cameras.new('cam')
    cd.sensor_fit, cd.sensor_height, cd.clip_start, cd.clip_end = 'VERTICAL', 24, .02, 60
    cam = bpy.data.objects.new('cam', cd)
    cam.rotation_mode = 'QUATERNION'
    sc.collection.objects.link(cam)
    sc.camera = cam
    for f, c in enumerate(job['cam']):
        cam.location = c['eye']
        cam.rotation_quaternion = (Vector(c['look']) - Vector(c['eye'])).to_track_quat('-Z', 'Y')
        cd.lens = 12 / math.tan(math.radians(c['fov']) / 2)
        cam.keyframe_insert('location', frame=f)
        cam.keyframe_insert('rotation_quaternion', frame=f)
        cd.keyframe_insert('lens', frame=f)
        if f + 1 < len(job['cam']) and job['cam'][f + 1]['shot'] != c['shot']:       # a cut: hold until the next frame
            for o in (cam, cd):
                for layer in o.animation_data.action.layers:
                    for strip in layer.strips:
                        for bag in strip.channelbags:
                            for cu in bag.fcurves:
                                cu.keyframe_points[-1].interpolation = 'CONSTANT'
    cd.dof.use_dof = True
    cd.dof.focus_distance, cd.dof.aperture_fstop = 1, 8
    # light: a bright studio
    gm = bpy.data.meshes.new('ground')
    gm.from_pydata([(-300, -300, 0), (300, -300, 0), (300, 300, 0), (-300, 300, 0)], [], [(0, 1, 2, 3)])
    g = bpy.data.objects.new('ground', gm)
    gm.materials.append(plain(dict(name='studio', rgb=(.93, .94, .955), metal=0, rough=.9)))
    sc.collection.objects.link(g)
    wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True
    bg = next(n for n in wd.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = (.88, .91, .96, 1); bg.inputs[1].default_value = .62
    C = Vector((.42, .28, .85))
    pb.area('key', C + Vector((1.3, -1.5, 2.0)), C, 1.1, 62, (1, .97, .93))
    pb.area('rim', C + Vector((-1.5, 1.7, 1.5)), C, 1.2, 40, (.90, .95, 1))
    pb.area('fill', C + Vector((1.9, 1.2, 1.0)), C, 1.6, 16)
    # engine
    sc.render.engine = 'CYCLES'
    cy = sc.cycles
    cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = job['samples'], True, .03
    cy.use_denoising, cy.max_bounces, cy.seed = True, 5, 1
    cy.sample_clamp_indirect = 4
    pr = bpy.context.preferences.addons['cycles'].preferences
    dev = 'CPU'
    for t in ('OPTIX', 'CUDA'):
        try:
            pr.compute_device_type = t
            pr.get_devices()
            if any(x.type == t for x in pr.devices):
                for x in pr.devices:
                    x.use = x.type == t
                dev = t
                break
        except Exception:
            pass
    cy.device = 'GPU' if dev != 'CPU' else 'CPU'
    if dev == 'OPTIX':
        cy.denoiser = 'OPTIX'
    r = sc.render
    r.use_persistent_data = True
    r.resolution_x, r.resolution_y = job['w'], job['h']
    r.use_motion_blur, r.motion_blur_shutter, r.motion_blur_position = True, .4, 'START'
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    sc.view_settings.exposure = .45
    r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.compression = 'PNG', 'RGB', 30
    out = os.path.join(job['work'], 'frames' if job['only'] is None else 'look')
    os.makedirs(out, exist_ok=True)
    n0, t0 = 0, time.time()
    for f in job['only'] if job['only'] is not None else range(len(job['cam'])):
        path = os.path.join(out, f'f{f:04d}.png')
        if job['only'] is None and os.path.exists(path):
            continue
        sc.frame_set(f)
        cd.dof.focus_distance = job['cam'][f]['focus']
        r.filepath = path
        bpy.ops.render.render(write_still=True)
        n0 += 1
        if job['only'] is not None or n0 % 30 == 1:
            print(f'FRAME {f} {dev} {(time.time() - t0) / n0:.2f} s each', flush=True)


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == '--blender':
        draw(sys.argv[2])
    elif len(sys.argv) < 2 or sys.argv[1] not in ('run', 'frames', 'film', 'stills'):
        print(__doc__)
    else:
        globals()[sys.argv[1]](words(sys.argv[2:]))
