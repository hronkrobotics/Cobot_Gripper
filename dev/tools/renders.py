"""The big pictures of the website and of the report, made from the CAD.

    python dev/tools/renders.py                              all of them
    python dev/tools/renders.py render_link_exploded         only these
    python dev/tools/renders.py render_link_exploded quick=1 small and fast, into the work folder only, to look at the places of the parts

render_link, render_rail                    three quarter view, half open (70 mm)
render_link_exploded, render_rail_exploded  every part moved away along the axis it goes in, seen without perspective
Written to dev/site/img/<name>.webp on a light background, the exploded views also to docs/report/fig/<name>.png on white, 2400 pixels wide.
The pictures with a robot, a bin or a tray come from the simulation: dev/tools/hero_film.py stills
Needs the Python of the CAD kit, Pillow and BPY_PYTHON (see mechanical/cadkit/photo.py)."""
import fnmatch
import json
import math
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KIT = os.path.join(ROOT, 'mechanical', 'cadkit')
SITE, FIG = os.path.join(ROOT, 'dev', 'site', 'img'), os.path.join(ROOT, 'docs', 'report', 'fig')
LIGHT = (0xEE, 0xF0, 0xF3)

# ---- where the parts go in the exploded views (mm). First line that fits counts ---------------------------------------
# (group, part, where: 'y<0' and so on for the middle of the part, x away from the middle, y, z away from the middle plane or None: like the line before)
# x is counted outward on both sides, y and z as in the CAD: y to the front, z to the fingertips
ARM, KNU, FIN = 112, 162, 190
LINK = [
    # body, front to back along y
    ('body', 'Rear Door', '', 0, -215, 0), ('body', 'Back Shell', '', 0, -125, 0), ('body', 'Front Shell', '', 0, 235, 0), ('body', 'Rim Guard', '', 0, 205, 0),
    ('body', 'b688*', 'y<0', 0, -82, 0), ('body', 'b688*', 'y>0', 0, 192, 0), ('body', 'm3x50*', '', 0, -178, 0),
    ('body', 'insert_m3', 'y<-15', 22, -215, 0), ('body', 'm3x8_csk', 'y<-15', 42, -215, 0), ('body', 'insert_m3', 'z>60 x>20', 0, 204, 0), ('body', 'insert_m3', 'z>60 x<-20', 0, 204, 0), ('body', 'insert_m3', '', 0, -72, 0),
    ('body', 'olga_robot_cable', '', 62, -125, 0), ('body', 'Cable Grommet', '', 40, -125, 0), ('body', 'olga_cable_tie', '', None, None, None), ('body', 'USB Flap', '', 42, -125, 0),
    ('body', 'plug_link', '', None, None, None), ('body', 'ak45_10', '', 0, -20, 0), ('body', 'Motor Plate', '', 0, 30, 0), ('body', 'm2.5x8_csk', '', 0, 52, 0), ('body', 'm3x8_csk', '', 0, 52, 0),
    ('cam', 'Cam Disc', '', 0, 82, 0), ('cam', 'm2.5x8_csk', '', 0, 50, 0), ('cam', 'Stop Strip', '', 0, 100, 0),
    # foot, down
    ('body', 'Board', '', 0, 0, -48), ('body', 'm6x10_low', '', 0, 0, -66), ('body', 'Robot Plate', '', 0, 0, -102), ('body', 'dowel_6x12', '', 0, 0, -118), ('body', 'Centring Ring', '', 0, 0, -124),
    ('body', 'Foot Strip', '', 28, 0, -102), ('body', 'm4x10_csk', '', 52, 0, -102),
    # arms, up and to the side
    ('in?', 'Inner Arm*', '', 12, 0, ARM), ('out?', 'Outer Arm*', '', 92, 0, ARM), ('spr?', '*', '', 48, 0, ARM), ('sprB?', '*', '', 66, 0, ARM - 34), ('sprA?', '*', '', 34, 0, ARM + 34),
    ('in?', 'dowel_8x24', '', 12, -34, ARM), ('out?', 'dowel_8x24', 'y<0', 92, -34, ARM), ('out?', 'dowel_8x24', 'y>0', 92, 34, ARM),
    ('in?', 'standoff*', '', 12, 26, ARM), ('in?', 'Lever Plate*', '', 12, 50, ARM), ('in?', 'm4x10_csk', '', 12, 72, ARM), ('in?', 'Lever Cover*', '', 12, 98, ARM), ('in?', 'm2.5x5_csk', '', 12, 112, ARM),
    ('in?', 'dowel_8x12', '', 12, 70, ARM), ('in?', 'dowel_5x10', '', 12, 64, ARM), ('in?', 'b695zz', '', 12, 30, ARM), ('in?', 'shim*', '', None, None, None),
    ('in?', 'b695_2rs', 'y<0', 12, -22, ARM), ('in?', 'b695_2rs', 'y>0', 12, 22, ARM), ('out?', 'b695_2rs', 'y<0', 92, -22, ARM), ('out?', 'b695_2rs', 'y>0', 92, 22, ARM),
    ('in?', 'Pin Cap', '', 12, -40, ARM), ('out?', 'Pin Cap', '', 92, -40, ARM),
    # fingers
    ('fin?', 'Knuckle Seat', '', 50, 0, KNU), ('finR', 'dowel_5x36', '', 50, -48, KNU), ('finL', 'dowel_5x36', '', 50, 48, KNU), ('fin?', 'shim*', '', None, None, None), ('finR', 'nut_m5*', '', 50, 34, KNU), ('finL', 'nut_m5*', '', 50, -44, KNU),      # the nut goes into the open side of the knuckle
    ('fin?', 'Hard Finger*', '', 50, 0, FIN), ('fin?', 'TPU Pad*', '', 14, 0, FIN), ('fin?', 'm5_washer', '', 50, 0, FIN + 62), ('fin?', 'm5x16*', '', 50, 0, FIN + 66),
]
JAW, DECK = 132, 188
RAIL = [
    ('body', 'Front Shell', '', 0, 175, 0), ('body', 'Back Shell', '', 0, -175, 0),
    ('body', 'insert_m3', 'z>92 y>0', 0, 138, 0), ('body', 'insert_m3', 'z>92 y<0', 0, -138, 0), ('body', 'insert_m3', 'z<70', 0, 146, 0), ('body', 'm3x40*', '', 0, -232, 0), ('body', 'dowel_3x12', '', 0, -150, 0),
    ('body', 'nut_m3', '', 0, 0, 44), ('body', 'plug_rail', '', None, None, None), ('body', 'olga_robot_cable', '', 0, -205, 0), ('body', 'Cable Grommet', '', 0, -218, 0), ('body', 'tie_*', '', None, None, None), ('body', 'USB Flap', '', 48, -175, 0),
    # motor and pinion, one above the other along z
    ('body', 'ak45_10', '', 0, 0, -28), ('body', 'Motor Plate', '', 0, 0, 14), ('body', 'm2.5x8_csk', '', 0, 0, 32), ('pinion', 'Hub', '', 0, 0, 44), ('pinion', 'pinion*', '', 0, 0, 62), ('pinion', 'm2.5x8_csk', '', 0, 0, 24),
    ('body', 'm3_washer', '', None, None, None), ('body', 'm3x12_cap', '', 0, 0, -2),
    # foot, down
    ('body', 'Board', '', 0, 0, -62), ('body', 'm2x6*', '', 0, 0, -76), ('body', 'm6x10_low', '', 0, 0, -84), ('body', 'Robot Plate', '', 0, 0, -118), ('body', 'dowel_6x12', '', 0, 0, -134), ('body', 'Centring Ring', '', 0, 0, -140),
    ('body', 'Foot Strip', '', 28, 0, -118), ('body', 'm4x10_csk', '', 52, 0, -118),
    # rails and jaws. The jaw of the right finger runs on the front rail
    ('body', 'mgn9_rail*', 'y>0', 0, 92, JAW), ('body', 'mgn9_rail*', 'y<0', 0, -92, JAW), ('body', 'm3x6_cap', 'y>0', 0, 74, JAW), ('body', 'm3x6_cap', 'y<0', 0, -74, JAW),
    ('jawR', 'mgn9c', '', 0, 52, JAW), ('jawL', 'mgn9c', '', 0, -52, JAW), ('jaw?', 'shim*', '', None, None, None),
    ('jawR', 'm3x8_csk', '', 0, 6, JAW), ('jawL', 'm3x8_csk', '', 0, -6, JAW), ('jawR', 'Jaw', '', 0, 26, JAW), ('jawL', 'Jaw', '', 0, -26, JAW),
    ('jawR', 'rack*', '', 0, 26, JAW - 26), ('jawL', 'rack*', '', 0, -26, JAW - 26), ('jawR', 'm3x12_cap', '', 0, 26, JAW - 44), ('jawL', 'm3x12_cap', '', 0, -26, JAW - 44),
    ('jawR', 'Nose', '', 22, 0, JAW), ('jawL', 'Nose', '', 22, 0, JAW), ('jaw?', 'insert_m3', '', None, None, None), ('jawR', 'm3x12_csk', 'y>11', 22, 44, JAW), ('jawL', 'm3x12_csk', 'y<-11', 22, -44, JAW), ('jaw?', 'm3x12_csk', '', None, None, None),
    ('jaw?', 'Spring Plug', '', None, None, None), ('body', 'Spring Plug', '', 34, 0, JAW + 36), ('body', 'insert_m3', '', None, None, None), ('body', 'm3x20*', '', 62, 0, JAW + 36),
    ('spr??', '*', '', None, None, None), ('spr?', '*', '', 0, 0, JAW + 36), ('body', 'Stop*', '', None, None, None), ('body', 'Deck', '', 0, 0, DECK),
    ('fin?', 'Hard Finger*', '', 30, 0, DECK + 20), ('fin?', 'TPU Pad*', '', -2, 0, DECK + 20), ('fin?', 'm5_washer', '', 30, 0, DECK + 80), ('fin?', 'm5x16*', '', 30, 0, DECK + 84),
]
PICTURES = {
    'render_link': dict(g='link', open=70), 'render_rail': dict(g='rail', open=70),
    'render_link_exploded': dict(g='link', open=40, rules=LINK, view=(-1.05, 1, .50)), 'render_rail_exploded': dict(g='rail', open=60, rules=RAIL, view=(1.05, -1, .50)),
}


def rule(rules, g, part, c):
    for G, p, where, x, y, z in rules:
        if fnmatch.fnmatchcase(g, G) and fnmatch.fnmatchcase(part, p) and all(eval(q, {}, dict(x=c[0], y=c[1], z=c[2])) for q in where.split()):
            return None if x is None else (x * (1 if c[0] > 0 else -1), y, z)
    raise SystemExit(f'no line for {g} {part}')


def collect(A, folder, name, p):
    """the parts of one picture in one file. Parts with None in the list (thin shims, ties, plugs) are left out"""
    import numpy as np
    arr, items = {}, []
    for i, g, part, f, step in A.place(float(p['open'])):
        v, t = A.world_mesh(part, f)
        if 'rules' in p:
            s = rule(p['rules'], g, part, (v.min(0) + v.max(0)) / 2)
            if s is None:
                continue
            v = v + np.array(s, float)
        q = A.T.PARTS[part]
        arr[f'v{len(items)}'], arr[f't{len(items)}'] = v.astype(np.float32), t.astype(np.int32)
        items.append(dict(name=part, mat=q.get('mat') or '', col=A.colour(part), own='col' in q))
    npz = os.path.join(folder, name + '.npz')
    np.savez(npz, **arr)
    return dict(npz=npz, items=items, path=os.path.join(folder, name + '.png'), view=p.get('view'), ortho='rules' in p)


def main(argv):
    from PIL import Image
    k = dict(q.split('=', 1) for q in argv if '=' in q)
    names = [q for q in argv if '=' not in q] or list(PICTURES)
    quick = 'quick' in k
    work = k.get('work') or tempfile.mkdtemp(prefix='olga_renders_')
    os.makedirs(work, exist_ok=True)
    bpy = os.environ.get('BPY_PYTHON') or sys.exit('Set BPY_PYTHON to the Python that has bpy (see mechanical/cadkit/photo.py).')
    if '--one' not in argv and len({PICTURES[n]['g'] for n in names}) > 1:      # table.py of two hands have the same name: one process each
        return max(subprocess.call([sys.executable, os.path.abspath(__file__), *[n for n in names if PICTURES[n]['g'] == g], *[q for q in argv if '=' in q]]) for g in ('link', 'rail'))
    sys.path.insert(0, KIT)
    import asm
    A = asm.Asm(PICTURES[names[0]]['g'])
    jobs = [collect(A, work, n, PICTURES[n]) | dict(w=900 if quick else 2400 if 'rules' in PICTURES[n] else 1600, samples=24 if quick else 160) for n in names]
    f = os.path.join(work, 'jobs.json')
    json.dump(jobs, open(f, 'w', encoding='utf8'))
    r = subprocess.run([bpy, os.path.abspath(__file__), '--blender', f], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding='utf8', errors='replace')
    print('\n'.join(q for q in r.stdout.splitlines() if q.startswith('PICTURE')))
    if r.returncode:
        print(r.stdout[-800:], r.stderr[-3000:])
        return r.returncode
    for n, j in zip(names, jobs):
        im = Image.open(j['path']).convert('RGBA')
        if quick:
            Image.alpha_composite(Image.new('RGBA', im.size, (*LIGHT, 255)), im).convert('RGB').save(os.path.join(work, n + '.jpg'), quality=90)
            continue
        if 'rules' in PICTURES[n]:
            os.makedirs(FIG, exist_ok=True)
            Image.alpha_composite(Image.new('RGBA', im.size, (255, 255, 255, 255)), im).convert('RGB').save(os.path.join(FIG, n + '.png'), optimize=True)
            im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
        webp(Image.alpha_composite(Image.new('RGBA', im.size, (*LIGHT, 255)), im).convert('RGB'), n)
    return 0


def webp(im, name, limit=245_000):
    """dev/site/img/<name>.webp, best quality that stays under the limit"""
    f = os.path.join(SITE, name + '.webp')
    for q in range(90, 40, -5):
        im.save(f, quality=q, method=6)
        if os.path.getsize(f) < limit:
            break
    print(f'{name}.webp {im.width} x {im.height}, {os.path.getsize(f) / 1000:.0f} kB, quality {q}')


# ---- inside Blender ------------------------------------------------------------------------------------------------
def draw(jobfile):
    import bpy
    import numpy as np
    from mathutils import Vector
    J = json.load(open(jobfile, encoding='utf8'))
    none = jobfile + '.none'
    open(none, 'w').write('[]')
    sys.argv[1:] = [none]                                              # photo_blender.py draws a list of jobs when it is loaded: an empty one
    sys.path.insert(0, KIT)
    import photo_blender as pb
    for job in J:
        if not job['ortho']:                                           # the same picture as in the documents
            pb.scene(dict(job, view='iso', h=round(job['w'] * .75), ground=1, zoom=1.0))
            print('PICTURE', job['path'], flush=True)
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        z = np.load(job['npz'])
        P = []
        for i, it in enumerate(job['items']):
            v, t = z[f'v{i}'], z[f't{i}']
            me = bpy.data.meshes.new(it['name'])
            me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel())
            me.loops.add(3 * len(t)); me.loops.foreach_set('vertex_index', t.ravel())
            me.polygons.add(len(t)); me.polygons.foreach_set('loop_start', np.arange(0, 3 * len(t), 3, dtype=np.int32))
            me.update(calc_edges=True)
            me.materials.append(pb.material(it['mat'], tuple(it['col']), it['own']))
            me.shade_smooth()
            me.set_sharp_from_angle(angle=math.radians(28))
            sc.collection.objects.link(bpy.data.objects.new(it['name'], me))
            P.append(v[::max(1, len(v) // 300)])
        P = np.vstack(P)
        d = Vector(job['view']).normalized()
        q = (-d).to_track_quat('-Z', 'Y')
        r = np.array(q.to_matrix())
        p = P @ r
        lo, hi = p.min(0), p.max(0)
        size = float(np.linalg.norm(P.max(0) - P.min(0)))
        cam = bpy.data.cameras.new('cam')
        w, h = (hi - lo)[:2] * 1.06
        cam.type, cam.sensor_fit, cam.ortho_scale, cam.clip_end = 'ORTHO', 'HORIZONTAL', w, 1e5
        o = bpy.data.objects.new('cam', cam)
        o.rotation_euler = q.to_euler()
        c = Vector((r @ ((lo + hi) / 2)).tolist())
        o.location = c + d * size * 2
        sc.collection.objects.link(o)
        sc.camera = o
        sc.render.resolution_x, sc.render.resolution_y = job['w'], round(job['w'] * h / w)
        wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True
        bg = next(n for n in wd.node_tree.nodes if n.type == 'BACKGROUND')
        bg.inputs[0].default_value = (.88, .90, .94, 1); bg.inputs[1].default_value = 1.0
        right, u, k = d.cross(Vector((0, 0, 1))).normalized(), Vector((0, 0, 1)), size * size
        pb.area('key', c + (d * 1.0 - right * 1.5 + u * 1.7) * size, c, size * 1.1, 15 * k)
        pb.area('rim', c + (-d * 1.3 + right * 1.3 + u * 1.2) * size, c, size, 18 * k, (.92, .96, 1))
        pb.area('fill', c + (d * 1.4 + right * 1.6 + u * .35) * size, c, size * 1.6, 7 * k, (1, .97, .93))
        sc.render.engine = 'CYCLES'
        cy = sc.cycles
        cy.samples, cy.use_denoising, cy.max_bounces = job['samples'], True, 6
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
        sc.view_settings.view_transform = 'AgX'
        try:
            sc.view_settings.look = 'AgX - Medium High Contrast'
        except Exception:
            pass
        sc.view_settings.exposure = .3
        sc.render.film_transparent = True
        sc.render.image_settings.color_mode = 'RGBA'
        sc.render.filepath = job['path']
        bpy.ops.render.render(write_still=True)
        print('PICTURE', job['path'], len(job['items']), 'parts', flush=True)


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == '--blender':
        draw(sys.argv[2])
    else:
        sys.exit(main(sys.argv[1:]))
