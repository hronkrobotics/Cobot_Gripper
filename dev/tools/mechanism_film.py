"""The moving pictures of the open hands, closed to open to closed, drawn with the real CAD in Blender: OLGA Link and OLGA Rail without their front shell, OLGA Iris without its crown.

    python dev/tools/mechanism_film.py                       all hands: frames, films, first pictures and GIFs. Goes on where it stopped
    python dev/tools/mechanism_film.py frames link           only the frames of one hand
    python dev/tools/mechanism_film.py frames rail at=0,.5,1 only these places of the way (0 closed, 1 open), into the folder look, to see them
    python dev/tools/mechanism_film.py film                  frames to dev/site/video/mechanism_*.mp4, dev/site/img/mechanism_*.webp and docs/img/*_moving.gif

Words after the command: work=<folder for the frames>, samples=48, w=1200.
Needs the Python of the CAD kit, Pillow, imageio-ffmpeg, and BPY_PYTHON for the frames (see mechanical/cadkit/photo.py).

Every place of every part comes from groups() in mechanical/<hand>/table.py, the same table the overlap check uses, springs included.
The motor angle runs like a pendulum, so the hand never stops hard, and the way back is the same frames in reverse.
Orange: what the motor turns. Blue: what it pushes. Everything else is gray, whatever its real color. What stands in front of the drive is
left out: HANDS says what. The lower ends of the blue levers are see-through, so that the rollers behind them are seen. So are the arms of OLGA Iris, which lie above the gears."""
import fnmatch
import json
import math
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KIT = os.path.join(ROOT, 'mechanical', 'cadkit')
N, FPS = 72, 30                                                         # places on the way from closed to open; frames per second of the film
W, H = 1200, 1080
START = 34                                                              # the film begins at this place
BACK = (0xEE, 0xF0, 0xF3)
#         color, metallic, roughness
LOOK = {'drive': ((.93, .36, .06), 0, .42), 'push': ((.10, .36, .78), 0, .42), 'body': ((.50, .52, .55), 0, .60), 'arm': ((.74, .755, .78), 0, .55), 'finger': ((.62, .635, .66), 0, .55),
        'pad': ((.30, .31, .33), 0, .7), 'motor': ((.36, .37, .40), .3, .45), 'steel': ((.80, .81, .83), 1, .28), 'roller': ((.97, .97, .97), .2, .25), 'spring': ((.10, .11, .13), .2, .38),
        'dark': ((.20, .21, .23), .2, .5), 'board': ((.42, .50, .46), 0, .6), 'glass': ((.74, .755, .78), 0, .55, .42)}                       # a fourth number: how much you see of it
# hide: (group, part, where) not drawn, where: 'front' = only the half in front of the middle, seen in the closed hand. look: (group, part, look), first line that fits counts
# cut: (group, part, half that stays). view: direction from the hand to the camera, +y is the front
HANDS = {
    'link': dict(view=(0, 1, .10), cut=[],
                 hide=[('*', q, '') for q in ('Front Shell', 'Rim Guard', 'Lever Cover*', 'm2.5x5_csk', 'm3x50*', 'Foot Strip', 'olga_robot_cable', 'Cable Grommet', 'olga_cable_tie', 'm6*', 'Centring Ring')] + [('body', 'm4x10_csk', ''), ('in?', 'shim*', '')],
                 look=[('*', 'Cam Disc', 'drive'), ('*', 'Lever Plate*', 'push'), ('*', 'b695zz', 'roller'), ('*', 'spring_*', 'spring'), ('*', '* Arm *', 'arm'), ('*', 'Spring *', 'arm'), ('*', 'Knuckle*', 'finger')]),
    'rail': dict(view=(0, 1, .55), cut=[('jawR', 'Jaw', 'x>1.6')],      # the long arm of the front jaw, its rail and its spring stand in front of the gear. The rear ones are the same parts
                 hide=[('*', q, '') for q in ('Front Shell', 'Deck', 'Foot Strip', 'm3x40*', 'm4x10*', 'insert_m3', 'olga_robot_cable', 'Cable Grommet', 'olga_cable_tie', 'm6*', 'Centring Ring', 'nut_m3')]
                 + [('*', q, 'front') for q in ('spring_*', 'Spring Plug', 'Stop*', 'mgn9*', 'm3x6*', 'm3x8*', 'm3x20*', 'shim_3x6*', 'Nose')] + [('jawR', 'm3x12_c*', ''), ('body', 'm3x12_cap', 'front'), ('body', 'm3_washer', 'front')],
                 look=[('*', 'pinion*', 'drive'), ('*', 'Hub', 'drive'), ('*', 'rack*', 'push'), ('*', 'spring_*', 'spring'), ('*', 'Jaw', 'arm'), ('*', 'Nose', 'arm'), ('*', 'Spring Plug', 'arm'), ('*', 'Stop*', 'dark')]),
    'iris': dict(view=(.25, -.70, 1.25), cut=[],
                 hide=[('*', q, '') for q in ('Crown', 'm4x35_csk', 'm6x12_csk', 'b6805', 'olga_robot_cable', 'Cable Grommet', 'olga_cable_tie', 'Foot Strip', 'm4x10_csk', 'Centring Ring')],
                 look=[('*', 'pinion*', 'drive'), ('*', 'Hub', 'drive'), ('*', 'Sector', 'push'), ('*', 'Arm', 'glass'), ('*', 'Body', 'body'), ('*', 'Finger Sleeve', 'finger'), ('*', 'spring_*', 'spring')])}
REST = [('Hard Finger*', 'finger'), ('TPU Pad*', 'pad'), ('ak45*', 'motor'), ('*Shell', 'body'), ('Rear Door', 'body'), ('Pin Cap', 'arm'), ('Stop*', 'dark'), ('olga_board*', 'board'), ('*board*', 'board'), ('plug*', 'dark'), ('USB*', 'body')]


def words(a):
    k = dict(q.split('=', 1) for q in a if '=' in q)
    k['names'] = [q for q in a if '=' not in q] or list(HANDS)
    k.setdefault('work', os.path.join(tempfile.gettempdir(), 'olga_mechanism_film'))
    return k


# ---- the CAD -----------------------------------------------------------------------------------------------------
def way(A, hand):
    """place 0 to 1 -> opening (mm): the motor angle swings like a pendulum. Turned back from the angle, because near its parking place the disc of OLGA Link turns while the fingers stand still"""
    turn = {'link': lambda: A.T.D.phi, 'rail': lambda: A.T.TD.P.motor_deg, 'iris': lambda: A.T.D.motor_deg}[hand]()
    first, last = A.T.D.CLOSED if hand == 'iris' else 0.0, max(A.T.OPENINGS)
    end = turn(last)

    def opening(u):
        want, lo, hi = end * (1 - math.cos(math.pi * u)) / 2, first, last
        for _ in range(60):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if turn(m) < want else (lo, m)
        return hi
    return opening


def fits(rules, g, part):
    return [r for r in rules if fnmatch.fnmatchcase(g, r[0]) and fnmatch.fnmatchcase(part, r[1])]


def collect(hand, folder, places):
    """scene.npz and scene.json: every mesh in the frame of its part, and where it is at each of the places"""
    import numpy as np
    sys.path.insert(0, KIT)
    import asm
    from frames import apply, inverse, matrix4, mul
    from photo import cut_mesh
    A = asm.Asm(hand)
    o = way(A, hand)
    G = [A.T.groups(o(u)) for u in places]
    G0 = A.T.groups(min(A.T.OPENINGS))
    arr, items, seen, pose = {}, [], {}, []
    R = HANDS[hand]
    rollers = {g: f[0] for g, p, f, _ in A.T.CH if p == 'b695zz'}
    for g, part, f, _ in A.T.CH:
        v, t = A.mesh(part)
        w = np.array(matrix4(mul(G0[g], f)), float)
        front = float((v @ w[:3, :3].T + w[:3, 3])[:, 1].mean()) > 0
        if any(not r[2] or front for r in fits(R['hide'], g, part)):
            continue
        cut = next((r[2] for r in fits(R['cut'], g, part)), None)
        key = f'{part} {cut}'
        if key not in seen:
            seen[key] = len(seen)
            v, t = cut_mesh(v, t, cut) if cut else (v, t)
            arr[f'v{seen[key]}'], arr[f't{seen[key]}'] = v.astype(np.float32), t.astype(np.int32)
        look = next((r[2] for r in fits(R['look'], g, part)), None) or next((q for p, q in REST if fnmatch.fnmatchcase(part, p)), None) \
            or ('steel' if A.T.PARTS[part].get('mat') in ('steel', 'stainless', '6061', 'brass') else 'body')
        it = dict(name=part, mesh=seen[key], look=look)
        if part.startswith('Lever Plate'):                              # a round window, so that the roller behind the end of the lever is seen
            it['window'] = apply(inverse(f), rollers[g])
        if part == 'Cam Disc':                                          # the grooves are drawn darker than the face of the disc
            it['face'] = float(arr[f'v{seen[key]}'][:, 1].max())
        items.append(it)
        pose.append([matrix4(mul(q[g], f)) for q in G])
    arr['pose'] = np.array(pose, np.float64)
    os.makedirs(folder, exist_ok=True)
    np.savez(os.path.join(folder, 'scene.npz'), **arr)
    json.dump(items, open(os.path.join(folder, 'scene.json'), 'w'))
    print(f'{hand}: {len(items)} parts, {len(places)} places')


def frames(k):
    names = [q for q in k['names'] if q in HANDS] or list(HANDS)
    if len(names) > 1:                                                  # table.py of two hands have the same name: one process each
        return max(subprocess.call([sys.executable, os.path.abspath(__file__), 'frames', n, *[f'{a}={b}' for a, b in k.items() if a != 'names']]) for n in names)
    hand = names[0]
    look = 'at' in k
    places = [float(q) for q in k['at'].split(',')] if look else [i / (N - 1) for i in range(N)]
    folder = os.path.join(k['work'], hand + ('_look' if look else ''))
    collect(hand, folder, places)
    w = int(k.get('w', W))
    job = dict(folder=folder, view=HANDS[hand]['view'], hand=hand, w=w, h=round(w * H / W / 2) * 2, samples=int(k.get('samples', 48)), new=look)
    f = os.path.join(folder, 'job.json')
    json.dump(job, open(f, 'w'))
    bpy = os.environ.get('BPY_PYTHON') or sys.exit('Set BPY_PYTHON to the Python that has bpy (see mechanical/cadkit/photo.py).')
    return subprocess.run([bpy, os.path.abspath(__file__), '--blender', f], stdin=subprocess.DEVNULL).returncode


# ---- frames to films ---------------------------------------------------------------------------------------------
def film(k):
    """there and back again: the way back is the same frames. Film and GIF begin half open, so that the first picture already tells something"""
    import imageio_ffmpeg
    from PIL import Image, ImageDraw, ImageFont
    names = [q for q in k['names'] if q in HANDS] or list(HANDS)
    order = [*range(N), *range(N - 2, 0, -1)]
    order = order[START:] + order[:START]

    def pic(hand, i, w):
        im = Image.open(os.path.join(k['work'], hand, f'f{i:03d}.png')).convert('RGBA')
        im = Image.alpha_composite(Image.new('RGBA', im.size, (*BACK, 255)), im).convert('RGB')
        return im if im.width == w else im.resize((w, round(w * H / W / 2) * 2), Image.LANCZOS)

    def every(i):
        ps = [pic(h, i, 360) for h in HANDS]
        im = Image.new('RGB', (360 * len(ps), ps[0].height + 34), BACK)
        d, font = ImageDraw.Draw(im), ImageFont.load_default(19)
        for n, (h, q) in enumerate(zip(HANDS, ps)):
            im.paste(q, (360 * n, 0))
            d.text((360 * n + 180, q.height + 14), 'OLGA ' + h.capitalize(), (71, 85, 105), font, 'mm')
        return im

    def encode(path, one, seq, args, limit, inp):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        im = one(seq[0])
        e = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{im.width}x{im.height}', *inp, '-i', '-', '-an', '-map_metadata', '-1', *args, path], stdin=subprocess.PIPE)
        for i in seq:
            e.stdin.write(one(i).tobytes())
        e.stdin.close()
        bad, mb = e.wait(), os.path.getsize(path) / 1e6
        print(f'{os.path.basename(path)}: {im.width} x {im.height}, {len(seq)} frames, {mb:.2f} MB' + (f'  TOO BIG, limit {limit} MB' if mb > limit else ''))
        return bad
    mp4 = ['-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'slow', '-crf', k.get('crf', '19'), '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', '-threads', '4']
    gif = ['-filter_complex', 'split[a][b];[a]palettegen=stats_mode=full[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle', '-loop', '0']
    bad = 0
    for h in names:
        bad |= encode(os.path.join(ROOT, 'dev', 'site', 'video', f'mechanism_{h}.mp4'), lambda i: pic(h, i, W), order, mp4, 1.5, ['-r', str(FPS)])
        bad |= encode(os.path.join(ROOT, 'docs', 'img', f'{h}_moving.gif'), lambda i: pic(h, i, 560), order[::2], gif, 4, ['-r', '100/7'])
        from renders import webp
        webp(pic(h, order[0], W), 'mechanism_' + h, 90_000)
    if len(names) == len(HANDS):
        bad |= encode(os.path.join(ROOT, 'docs', 'img', 'olga_moving.gif'), every, order[::2], gif, 6, ['-r', '100/7'])
    return bad


# ---- inside Blender ------------------------------------------------------------------------------------------------
def draw(jobfile):
    import time
    import bpy
    import numpy as np
    from mathutils import Matrix, Vector
    job = json.load(open(jobfile))
    none = os.path.join(job['folder'], 'none.json')
    open(none, 'w').write('[]')
    sys.argv[1:] = [none]                                              # photo_blender.py draws a list of jobs when it is loaded: an empty one
    sys.path.insert(0, KIT)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import photo_blender as pb
    sc = bpy.context.scene
    z = np.load(os.path.join(job['folder'], 'scene.npz'))
    I = json.load(open(os.path.join(job['folder'], 'scene.json')))
    pose = z['pose']

    def paint(look, window=None, face=None):
        key = f'{look} {window} {face}'
        if key in bpy.data.materials:
            return bpy.data.materials[key]
        m = bpy.data.materials.new(key)
        m.use_nodes = True
        nt = m.node_tree
        b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
        rgb, metal, rough, *clear = LOOK[look]
        b.inputs['Base Color'].default_value = (*(q ** 2.2 for q in rgb), 1)
        b.inputs['Metallic'].default_value, b.inputs['Roughness'].default_value = metal, rough
        if clear:
            b.inputs['Alpha'].default_value = clear[0]
        if window is not None:
            tc, di, ra = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeVectorMath'), nt.nodes.new('ShaderNodeMapRange')
            fl = nt.nodes.new('ShaderNodeVectorMath')
            fl.operation, di.operation = 'MULTIPLY', 'DISTANCE'
            fl.inputs[1].default_value = (1, 0, 1)
            di.inputs[1].default_value = (window[0], 0, window[2])
            for n, v in (('From Min', 6.9), ('From Max', 7.3), ('To Min', .08), ('To Max', 1.0)):
                ra.inputs[n].default_value = v
            nt.links.new(tc.outputs['Object'], fl.inputs[0])
            nt.links.new(fl.outputs[0], di.inputs[0])
            nt.links.new(di.outputs['Value'], ra.inputs['Value'])
            nt.links.new(ra.outputs[0], b.inputs['Alpha'])
        if face is not None:
            tc, xyz, ra = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeSeparateXYZ'), nt.nodes.new('ShaderNodeMapRange')
            mi = nt.nodes.new('ShaderNodeMix')
            mi.data_type = 'RGBA'
            ra.inputs['From Min'].default_value, ra.inputs['From Max'].default_value = face - 1.0, face - .5
            nt.links.new(tc.outputs['Object'], xyz.inputs[0])
            nt.links.new(xyz.outputs['Y'], ra.inputs['Value'])
            nt.links.new(ra.outputs[0], mi.inputs[0])
            full = tuple(q ** 2.2 for q in rgb)
            next(q for q in mi.inputs if q.type == 'RGBA' and q.name == 'A').default_value = (*(q * .42 for q in full), 1)
            next(q for q in mi.inputs if q.type == 'RGBA' and q.name == 'B').default_value = (*full, 1)
            nt.links.new(next(q for q in mi.outputs if q.type == 'RGBA'), b.inputs['Base Color'])
        return m

    def mesh(i, name):
        v, t = z[f'v{i}'], z[f't{i}']
        me = bpy.data.meshes.new(name)
        me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel())
        me.loops.add(3 * len(t)); me.loops.foreach_set('vertex_index', t.ravel())
        me.polygons.add(len(t)); me.polygons.foreach_set('loop_start', np.arange(0, 3 * len(t), 3, dtype=np.int32))
        me.update(calc_edges=True)
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(28))
        return me
    obs, P = [], []
    for n, it in enumerate(I):
        me = mesh(it['mesh'], it['name'])
        me.materials.append(paint(it['look'], it.get('window'), it.get('face')))
        ob = bpy.data.objects.new(it['name'], me)
        sc.collection.objects.link(ob)
        v = z[f"v{it['mesh']}"]
        soft = np.ptp(np.abs(np.linalg.norm(pose[n][:, :3, :3], axis=1) - 1), axis=0).max() > 1e-6 or np.abs(np.linalg.norm(pose[n][0][:3, :3], axis=0) - 1).max() > 1e-6
        obs.append((ob, v if soft else None))                          # a spring: its points move, the object stays
        q = v[::max(1, len(v) // 60)]
        for f in range(0, len(pose[n]), max(1, len(pose[n]) // 6)):
            P.append(q @ pose[n][f][:3, :3].T + pose[n][f][:3, 3])
        P.append(q @ pose[n][-1][:3, :3].T + pose[n][-1][:3, 3])
    P = np.vstack(P)
    lo, hi = P.min(0), P.max(0)
    size = float(np.linalg.norm(hi - lo))
    # camera: stands still, holds every place of the hand
    d = Vector(job['view']).normalized()
    q = (-d).to_track_quat('-Z', 'Y')
    r = np.array(q.to_matrix())
    cd = bpy.data.cameras.new('cam')
    cd.lens, cd.sensor_width, cd.clip_end = 100, 36, 1e5
    tx = cd.sensor_width / 2 / cd.lens
    ty = tx * job['h'] / job['w']
    c = (lo + hi) / 2
    p = (P - c) @ r
    for _ in range(4):
        dist = max((np.abs(p[:, 0]) * 1.07 / tx + p[:, 2]).max(), (np.abs(p[:, 1]) * 1.07 / ty + p[:, 2]).max())
        s = dist - p[:, 2]
        sx, sy = p[:, 0] / s, p[:, 1] / s
        mx, my = (sx.max() + sx.min()) / 2 * dist, (sy.max() + sy.min()) / 2 * dist
        p[:, 0] -= mx; p[:, 1] -= my
        c = c + r @ np.array([mx, my, 0])
    cam = bpy.data.objects.new('cam', cd)
    cam.location, cam.rotation_euler = Vector(c) + d * dist, q.to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam
    print(f"CAMERA {dist:.0f} mm away, picture {2 * tx * dist:.0f} x {2 * ty * dist:.0f} mm", flush=True)
    # light: soft, from the left above the camera
    wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True
    bg = next(n for n in wd.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = (.90, .92, .95, 1); bg.inputs[1].default_value = .8
    C, u, right, k = Vector((lo + hi) / 2), Vector((0, 0, 1)), d.cross(Vector((0, 0, 1))).normalized(), size * size
    pb.area('key', C + (d * 1.2 + right * 1.1 + u * 1.5) * size, C, size * 1.0, 13 * k)
    pb.area('rim', C + (-d * 1.2 - right * 1.2 + u * 1.3) * size, C, size, 9 * k)
    sc.render.engine = 'CYCLES'
    cy = sc.cycles
    cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = job['samples'], True, .02
    cy.use_denoising, cy.max_bounces, cy.seed, cy.transparent_max_bounces = True, 4, 1, 24
    pr = bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX', 'CUDA'):
        try:
            pr.compute_device_type = t
            pr.get_devices()
            if any(x.type == t for x in pr.devices):
                for x in pr.devices:
                    x.use = x.type == t
                cy.device = 'GPU'
                if t == 'OPTIX':
                    cy.denoiser = 'OPTIX'
                break
        except Exception:
            pass
    re = sc.render
    re.use_persistent_data, re.film_transparent = True, True
    re.resolution_x, re.resolution_y = job['w'], job['h']
    sc.view_settings.view_transform = 'Standard'                       # true colors, no film look
    re.image_settings.file_format, re.image_settings.color_mode, re.image_settings.compression = 'PNG', 'RGBA', 30
    t0, done = time.time(), 0
    for f in range(pose.shape[1]):
        path = os.path.join(job['folder'], f'f{f:03d}.png')
        if os.path.exists(path) and not job['new']:
            continue
        for n, (ob, v) in enumerate(obs):
            M = pose[n][f]
            if v is None:
                ob.matrix_world = Matrix(M.tolist())
            else:
                ob.data.vertices.foreach_set('co', (v @ M[:3, :3].T + M[:3, 3]).astype(np.float32).ravel())
                ob.data.update()
        re.filepath = path
        bpy.ops.render.render(write_still=True)
        done += 1
        if done % 12 == 1:
            print(f'FRAME {f} {(time.time() - t0) / done:.1f} s each', flush=True)


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == '--blender':
        draw(sys.argv[2])
    elif len(sys.argv) > 1 and sys.argv[1] not in ('frames', 'film'):
        print(__doc__)
    else:
        todo = sys.argv[1:2] or ['frames', 'film']
        for q in todo:
            bad = globals()[q](words(sys.argv[2:]))
            if bad:
                sys.exit(bad)
