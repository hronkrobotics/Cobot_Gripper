"""Runs inside Blender's Python, called by photo.py. Input: a JSON file with a list of scenes (meshes in mm)."""
import json
import math
import sys

import bpy
import numpy as np
from mathutils import Vector

VIEWS = dict(iso=(1, -1.7, .75), isoback=(-1, 1.7, .75), front=(0, -1, .05), back=(0, 1, .05), left=(-1, 0, .05), right=(1, 0, .05), low=(.8, -1.6, .12), high=(.7, -1.1, 1.5), top=(0, -.01, 1))
#        base colour, metallic, roughness, bump
MATS = {'petcf': ((.020, .021, .024), 0, .58, .35), 'asagf': ((.86, .23, .03), 0, .50, .15), 'tpu': ((.90, .27, .03), 0, .55, .05), 'peba': ((.78, .78, .74), 0, .45, .05),
        '6061': ((.78, .79, .81), 1, .34, .04), 'steel': ((.52, .53, .55), 1, .26, 0), 'stainless': ((.62, .63, .65), 1, .24, 0), 'brass': ((.80, .58, .25), 1, .28, 0),
        'pom': ((.85, .85, .85), 0, .35, 0), 'copper': ((.75, .38, .22), 1, .30, 0), 'pcb': ((.01, .13, .06), 0, .35, 0), 'rubber': ((.03, .03, .03), 0, .8, .1)}


def material(mat, col, own):
    key = f'{mat}|{col if own or mat not in MATS else ""}'
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    base, metal, rough, bump = MATS.get(mat, (tuple(q ** 2.2 for q in col), 0, .45, 0))
    if own and mat in MATS and MATS[mat][1] == 0:
        base = tuple(q ** 2.2 for q in col)
    elif own and mat in MATS and (max(col) < .45 or max(col) - min(col) > .25):      # metal with a dark or bright colour of its own: anodised, black oxide or painted
        base, metal, rough = tuple(q ** 2.2 for q in col), .35, .45
    b.inputs['Base Color'].default_value = (*base, 1)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    if bump:
        tc = nt.nodes.new('ShaderNodeTexCoord'); no = nt.nodes.new('ShaderNodeTexNoise'); bu = nt.nodes.new('ShaderNodeBump')
        no.inputs['Scale'].default_value = 1.6 if metal == 0 else .8
        no.inputs['Detail'].default_value = 3
        bu.inputs['Strength'].default_value = bump
        bu.inputs['Distance'].default_value = .05
        nt.links.new(tc.outputs['Object'], no.inputs['Vector'])
        nt.links.new(no.outputs[0], bu.inputs['Height'])
        nt.links.new(bu.outputs['Normal'], b.inputs['Normal'])
    return m


def area(name, loc, target, size, power, col=(1, 1, 1)):
    d = bpy.data.lights.new(name, 'AREA')
    d.energy, d.size, d.color = power, size, col
    o = bpy.data.objects.new(name, d)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.collection.objects.link(o)


def pull(sc, obs, i, p, v):
    """a small part stands out of its hole on a thin line (build guide). sign 0: the direction with more free way"""
    ob = obs[i]
    if 'shift' in p:
        d = Vector(p['shift'])
    else:
        a = Vector(p['axis']).normalized()
        c = Vector(((v.min(0) + v.max(0)) / 2).tolist())
        sign = p['sign']
        if not sign:
            free = {}
            for s in (1, -1):
                dg = bpy.context.evaluated_depsgraph_get()
                o, far = c + a * s * p['by'] * .55, 0.0
                hit, loc, _, _, _, _ = sc.ray_cast(dg, o, a * s)
                free[s] = (loc - o).length if hit else 1e4
            sign = max(free, key=free.get)
        d = a * sign * p['by']
    ob.location = d
    c = Vector(((v.min(0) + v.max(0)) / 2).tolist())
    cu = bpy.data.curves.new('way', 'CURVE')
    cu.dimensions, cu.bevel_depth = '3D', .22
    sp = cu.splines.new('POLY')
    sp.points.add(1)
    sp.points[0].co, sp.points[1].co = (*c, 1), (*(c + d), 1)
    way = bpy.data.objects.new('way', cu)
    way['i'] = -1
    cu.materials.append(material('', (.10, .36, .86), True))
    sc.collection.objects.link(way)
    bpy.context.view_layer.update()
    return np.array(d)


def marks(sc, cam, job, z, obs):
    """for every number the best visible point on one of its parts, in picture coordinates 0 to 1 (y down)"""
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    rng = np.random.default_rng(3)
    eye, best = cam.matrix_world.translation, {}
    for i, it in enumerate(job['items']):
        if 'label' not in it:
            continue
        v, t = z[f'v{i}'] + np.array(obs[i].location), z[f't{i}']
        tri = v[t]
        ar = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
        k = rng.choice(len(tri), 160, p=ar / ar.sum())
        w = rng.dirichlet((1, 1, 1), 160)
        see = []
        for q in (tri[k] * w[:, :, None]).sum(1):
            q = Vector(q.tolist())
            hit, loc, _, _, o, _ = sc.ray_cast(dg, eye, (q - eye).normalized())
            u = world_to_camera_view(sc, cam, q)
            if hit and o.get('i') == i and (loc - q).length < .3 and 0 < u.x < 1 and 0 < u.y < 1:
                see.append((u.x, 1 - u.y))
        c = world_to_camera_view(sc, cam, Vector(v.mean(0).tolist()))
        if see:
            s = np.array(see)
            s = s[np.abs(s - np.median(s, 0)).sum(1).argmin()]
            cand = (len(see) * ar.sum(), dict(x=float(s[0]), y=float(s[1]), seen=True))
        else:
            cand = (-1.0, dict(x=min(max(c.x, .02), .98), y=min(max(1 - c.y, .02), .98), seen=False))
        n = str(it['label'])
        if n not in best or cand[0] > best[n][0]:
            best[n] = cand
    with open(job['path'] + '.json', 'w', encoding='utf8') as h:
        json.dump({n: q[1] for n, q in best.items()}, h)


def scene(job):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    z = np.load(job['npz'])
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    pts, obs = [], []
    for i, it in enumerate(job['items']):
        v, t = z[f'v{i}'], z[f't{i}']
        me = bpy.data.meshes.new(it['name'])
        me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel())
        me.loops.add(3 * len(t)); me.loops.foreach_set('vertex_index', t.ravel())
        me.polygons.add(len(t)); me.polygons.foreach_set('loop_start', np.arange(0, 3 * len(t), 3, dtype=np.int32))
        me.update(calc_edges=True)
        me.materials.append(material(it['mat'], tuple(it['col']), it['own']))
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(28))
        ob = bpy.data.objects.new(it['name'], me)
        ob['i'] = i
        sc.collection.objects.link(ob)
        obs.append(ob)
    for i, it in enumerate(job['items']):
        v = z[f'v{i}']
        if it.get('pull'):
            v = v + pull(sc, obs, i, it['pull'], v)
        lo, hi = np.minimum(lo, v.min(0)), np.maximum(hi, v.max(0))
        if it.get('fit', True):
            pts.append(v[::max(1, len(v) // 400)])
    pts = np.vstack(pts)
    c, size = (lo + hi) / 2, float(np.linalg.norm(hi - lo))
    vw = job.get('view', 'iso')
    d = Vector(VIEWS[vw] if vw in VIEWS else [float(q) for q in vw.split(',')]).normalized()
    w, h = int(job.get('w', 1800)), int(job.get('h', 1350))
    cam = bpy.data.cameras.new('cam')
    cam.lens, cam.sensor_width = 85, 36
    cam.clip_end = 1e5
    o = bpy.data.objects.new('cam', cam)
    q = (-d).to_track_quat('-Z', 'Y')
    o.rotation_euler = q.to_euler()
    # move back until every point is inside the frame
    r = np.array(q.to_matrix())
    p = (pts - c) @ r                                   # camera axes: x right, y up, -z forward
    tx = cam.sensor_width / 2 / cam.lens
    ty = tx * h / w
    m = 1.12 / float(job.get('zoom', 1))
    for _ in range(3):
        dist = max((np.abs(p[:, 0]) * m / tx + p[:, 2]).max(), (np.abs(p[:, 1]) * m / ty + p[:, 2]).max())
        k = dist - p[:, 2]
        sx, sy = p[:, 0] / k, p[:, 1] / k
        p[:, 0] -= (sx.max() + sx.min()) / 2 * dist
        p[:, 1] -= (sy.max() + sy.min()) / 2 * dist
        c = c + r @ np.array([(sx.max() + sx.min()) / 2 * dist, (sy.max() + sy.min()) / 2 * dist, 0])
    o.location = Vector(c) + d * dist
    sc.collection.objects.link(o)
    sc.camera = o
    sc.render.resolution_x, sc.render.resolution_y = w, h
    if any('label' in it for it in job['items']):
        marks(sc, o, job, z, obs)
    # ground and light, sizes follow the object
    if str(job.get('ground', 1)) != '0':
        s = 14 * size
        gm = bpy.data.meshes.new('ground')
        gm.from_pydata([(-s, -s, lo[2] - .2), (s, -s, lo[2] - .2), (s, s, lo[2] - .2), (-s, s, lo[2] - .2)], [], [(0, 1, 2, 3)])
        g = bpy.data.objects.new('ground', gm)
        g.is_shadow_catcher = True                      # only its shadow is kept, photo.py lays it on the background
        sc.collection.objects.link(g)
    wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True
    bg = next(n for n in wd.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = (.86, .88, .92, 1); bg.inputs[1].default_value = .75
    right = d.cross(Vector((0, 0, 1)))
    right = right.normalized() if right.length > 1e-3 else Vector((1, 0, 0))
    C, u = Vector((lo + hi) / 2), Vector((0, 0, 1))
    k = size * size
    area('key', C + (d * 1.0 - right * 1.5 + u * 1.7) * size, C, size * 1.1, 13 * k)
    area('rim', C + (-d * 1.3 + right * 1.3 + u * 1.2) * size, C, size * 1.0, 16 * k, (.92, .96, 1))
    area('fill', C + (d * 1.4 + right * 1.6 + u * .35) * size, C, size * 1.6, 5 * k, (1, .97, .93))
    # engine
    sc.render.engine = 'CYCLES'
    cy = sc.cycles
    cy.samples = int(job.get('samples', 96)); cy.use_denoising = True; cy.max_bounces = 6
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
        cy.denoiser = 'OPTIX'                           # on the graphics card, the other one needs a free processor
    sc.view_settings.view_transform = 'AgX'
    try:
        if job.get('look') == 'flat':                       # build guide: true colours, no film look
            sc.view_settings.view_transform = 'Standard'
        else:
            sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    sc.view_settings.exposure = float(job.get('exposure', .35))
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.filepath = job['path']
    bpy.ops.render.render(write_still=True)
    print('PHOTO', job['path'], dev, len(job['items']), 'parts', flush=True)


for job in json.load(open(sys.argv[1], encoding='utf8')):
    scene(job)
