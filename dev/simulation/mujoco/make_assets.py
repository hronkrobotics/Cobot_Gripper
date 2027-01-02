"""Makes the mesh files in assets/. Needed once in a fresh clone, and when the cell, the bin or the arm files change.

  python make_assets.py --arm path/to/TCP-IP-ROS-6AXis --step path/to/CR3_Robot_Cell/cad/CR3_Robot_Cell.step
  python make_assets.py --only bin

arm    a clone of https://github.com/Dobot-Arm/TCP-IP-ROS-6AXis
step   from a clone of https://github.com/hronkrobotics/CR3_Robot_Cell

cell/  one light STL per material from the cell STEP file, without the stand-in arm and gripper
cr3/   Dobot's own link meshes, copied unchanged, with their licence
parts/ the printable bins and the tray as STL and STEP
Needs build123d for the bin and cadquery-ocp to read the STEP file."""
import json
import math
import shutil
import argparse
from pathlib import Path

import numpy as np

from common import ASSETS, REPO, load, write_stl

SKIP = ('CR3 ', 'Gripper stand-in', 'OLGA ', 'Robot cable', 'Wrist plug')      # the arm and the hand on it, the simulation has its own
MAT = {'2040': 'alu', '2020': 'alu', 'Corner bracket': 'die', '5-hole': 'die', 'Caster corner': 'plate', 'Robot mounting': 'plate',
       'Levelling': 'frame', 'CC162': 'paint', 'Controller cam': 'web', 'Ballast cam': 'web', 'Concrete': 'concrete', 'Power bar': 'pbar',
       'Corner cleat': 'orange', 'E-stop bracket': 'orange', 'Camera mount': 'orange', 'Folding': 'steel', 'Ubuntu': 'laptop',
       'Emergency': 'yellow', 'USB camera': 'frame', 'Socket': 'screw'}
PLY = {'Left side': 0, 'Right side': 0, 'Shelf deck': 2, 'Rear cable': 2, 'Bolt-on': 2, 'Laptop tray': 2}      # name -> thickness axis


def face_materials(name, c, n, zmax):
    """material of each triangle from the part name, triangle centre c and normal n (part frame, mm)"""
    for k, ax in PLY.items():
        if name.startswith(k):
            return np.where(np.abs(n[:, ax]) > .7, 'ply', 'ply_edge')
    out = np.full(len(c), next(v for k, v in MAT.items() if name.startswith(k)), dtype=object)
    x, y, z = c.T
    if name == 'Levelling caster':
        out[(np.abs(x) < 13.2) & (np.hypot(y - 20, z + 58) < 25.3)] = 'nylon'
        out[(z < -75.9) & (np.hypot(x, y + 17) < 20)] = 'rubber'
    if name.startswith('Emergency stop'):
        out[z > zmax - 26] = 'red'
        out[(z > zmax - 40) & (z <= zmax - 26)] = 'black'
    if name.startswith('Ubuntu'):
        s = (n[:, 0] > .93) & (n[:, 2] > .2) & (z > 20)
        d = (c * n).sum(1)
        out[s & (d < d[s].max() - .4)] = 'screen'
        out[(n[:, 2] > .99) & (z < 16.5) & (z > 15)] = 'black'
    if name.startswith('CC162'):
        out[(y < -.5) | (y > 360.6)] = 'black'
    if name.startswith('USB camera'):
        out[(y < -25.01) & (np.abs(x) < 34)] = 'screen'
    return out


def triangles(shape, tol, ang):
    from OCP.BRep import BRep_Tool
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopLoc import TopLoc_Location
    from OCP.TopoDS import TopoDS
    BRepMesh_IncrementalMesh(shape, tol, False, ang, True)
    out, ex = [], TopExp_Explorer(shape, TopAbs_FACE)
    while ex.More():
        f = TopoDS.Face(ex.Current())
        loc = TopLoc_Location()
        tr = BRep_Tool.Triangulation_s(f, loc)
        if tr is not None:
            tf = loc.Transformation()
            pts = [tr.Node(k).Transformed(tf) for k in range(1, tr.NbNodes() + 1)]
            pts = np.array([(p.X(), p.Y(), p.Z()) for p in pts])
            idx = np.array([tr.Triangle(k).Get() for k in range(1, tr.NbTriangles() + 1)]) - 1
            out.append(pts[idx[:, ::-1] if f.Orientation() == TopAbs_REVERSED else idx])
        ex.Next()
    return np.concatenate(out)


def cell(step):
    from OCP.collections import Sequence_TDF_Label
    from OCP.STEPCAFControl import STEPCAFControl_Reader
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.TDataStd import TDataStd_Name
    from OCP.TDF import TDF_Label
    from OCP.TDocStd import TDocStd_Document
    from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ShapeTool as ST
    doc = TDocStd_Document(TCollection_ExtendedString('cell'))
    r = STEPCAFControl_Reader()
    r.SetNameMode(True)
    r.ReadFile(str(step))
    r.Transfer(doc)

    def label(x):
        n = TDataStd_Name()
        return n.Get().ToExtString() if x.FindAttribute(TDataStd_Name.GetID_s(), n) else '?'

    roots, comps = Sequence_TDF_Label(), Sequence_TDF_Label()
    XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()).GetFreeShapes(roots)
    ST.GetComponents_s(roots.Value(1), comps)
    cache, groups, used, board = {}, {}, 0, load('scene')['task_board']
    for i in range(1, comps.Length() + 1):
        ref = TDF_Label()
        ST.GetReferredShape_s(comps.Value(i), ref)
        name, tag = label(ref), ref.Tag()
        if name.startswith(SKIP):
            continue
        if not name.startswith(tuple(MAT) + tuple(PLY)):
            raise SystemExit(f'cell: no material for the part "{name}". Add it to MAT, PLY or SKIP at the top of this file')
        used += 1
        if tag not in cache:
            small = name.startswith(('Socket', 'Corner bracket', '5-hole', 'Levelling', 'Power bar'))
            T = triangles(ST.GetShape_s(ref), 1.0 if small else 0.5, 0.9 if small else 0.6)
            n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
            ln = np.linalg.norm(n, axis=1)
            T, n = T[ln > 1e-9], n[ln > 1e-9] / ln[ln > 1e-9, None]
            cache[tag] = T, face_materials(name, T.mean(1), n, T[..., 2].max())
        T, mat = cache[tag]
        t = ST.GetLocation_s(comps.Value(i)).Transformation()
        M = np.array([[t.Value(a, b) for b in range(1, 5)] for a in range(1, 4)])
        W = T @ M[:, :3].T + M[:, 3]
        if name.startswith('Bolt-on') or (name.startswith('Socket') and M[2, 3] > 750 and 390 < M[0, 3] < 690 and 120 < M[1, 3] < 520):
            W = W + [board['moved_x'], 0, 0]                          # task board and its four screws
        for k in set(mat):
            groups.setdefault(k, []).append(W[mat == k])
    d, tot = ASSETS / 'cell', 0
    d.mkdir(parents=True, exist_ok=True)
    for f in d.glob('*.stl'):
        f.unlink()
    for k, g in sorted(groups.items()):
        T = np.concatenate(g)
        tot += len(T)
        write_stl(d / f'{k}.stl', T.reshape(-1, 3), np.arange(3 * len(T)).reshape(-1, 3))
    (d / 'README.txt').write_text('Meshes of the rolling robot cell (from its CAD), made from its STEP file by make_assets.py.\n'
                                  'Millimetres, cell frame. One file per material. The arm and gripper in the STEP file are left out.\n', encoding='utf-8')
    print(f'cell: {used} parts, {tot} triangles, {len(groups)} materials')


def arm(src):
    src, dst = Path(src), ASSETS / 'cr3'
    meshes = next((m for m in (src / 'dobot_description/meshes/cr3', src / 'meshes/cr3') if m.exists()), None)
    if not meshes:
        print(f'arm: no meshes/cr3 in {src}. ' + ('Keeping the copies in assets/cr3' if list(dst.glob('*.STL')) else 'Clone https://github.com/Dobot-Arm/TCP-IP-ROS-6AXis and name its folder with --arm'))
        return
    dst.mkdir(parents=True, exist_ok=True)
    for f in meshes.glob('*.STL'):
        shutil.copyfile(f, dst / f.name)
    shutil.copyfile(src / 'LICENSE', dst / 'LICENSE')
    (dst / 'README.txt').write_text(
        'Dobot CR3 link meshes, metres, unchanged copies from\n'
        'https://github.com/Dobot-Arm/TCP-IP-ROS-6AXis (dobot_description/meshes/cr3), MIT, Copyright (c) 2023 Dobot, see LICENSE.\n\n'
        'Notes for use:\n'
        '* The base frame of these files is 6.5 mm above the mounting face (the manual gives 134.8 mm to joint 2, the files 128.3 mm).\n'
        '  arm_model.py lifts the base by 6.5 mm so the arm stands right.\n'
        '* The link masses in the files add up to 9.42 kg. The real arm weighs 16.5 kg.\n', encoding='utf-8')
    print('arm: copied')


def bin_(name='bin'):
    import build123d as b
    c = load('scene')[name]
    (x, y), h, w, f, k, t = c['outer'], c['height'], c['wall'], c['floor'], c['corner_cut'], math.radians(c.get('draft_deg', 0))

    def octagon(z, off):
        """cut through the bin at height z, moved in by `off`. The corner walls move in by the same amount"""
        a, d, e = x / 2 - (h - z) * math.tan(t) - off, y / 2 - (h - z) * math.tan(t) - off, (x + y) / 2 - k - ((h - z) * math.tan(t) + off) * 2 ** .5
        return b.Pos(0, 0, z) * b.make_face(b.Polyline((a, e - a), (e - d, d), (d - e, d), (-a, e - a), (-a, a - e), (d - e, -d), (e - d, -d), (a, a - e), close=True))

    side = w / math.cos(t)                                            # wall thickness measured level
    s = b.loft([octagon(0, 0), octagon(h, 0)]) - b.loft([octagon(f, side), octagon(h + 1, side)])
    for px, py in c['screw_holes']:
        s -= b.Pos(px, py, 0) * b.Cylinder(2.2, 3 * f)
        s -= b.Pos(px, py, f - 1.15) * b.Cone(2.2, 4.5, 2.3)
    d = ASSETS / 'parts'
    d.mkdir(parents=True, exist_ok=True)
    b.export_stl(s, str(d / f'{name}.stl'), .05, .3)
    b.export_step(s, str(d / f'{name}.step'))
    print(f'{name}: {s.volume / 1000:.1f} cm3, {s.volume * 1.27e-3:.0f} g if solid PETG, box {s.bounding_box().size}, valid {s.is_valid}')


if __name__ == '__main__':
    a = argparse.ArgumentParser(description='rebuilds the files in assets/')
    a.add_argument('--only', choices=['arm', 'bin', 'cell'])
    a.add_argument('--arm', default=str(REPO / '_media_in/cad/dobot_cr3'), help='folder with the files of the arm')
    a.add_argument('--step', default=str(REPO.parent / 'CR3_Robot_Cell/cad/CR3_Robot_Cell.step'), help='STEP file of the cell')
    a = a.parse_args()
    if a.only in (None, 'arm'):
        arm(a.arm)
    if a.only in (None, 'bin'):
        for k in ('bin', 'deep_bin', 'tray'):
            bin_(k)
    if a.only in (None, 'cell'):
        cell(a.step)
