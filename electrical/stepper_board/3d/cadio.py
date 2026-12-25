"""Reads and writes the 3D files: STEP with one product per part, body names, body colours and face colours, and a small GLB."""
import json
import os
import re
import struct

import numpy as np
from OCP.BRep import BRep_Builder, BRep_Tool
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepTools import BRepTools
from OCP.IMeshTools import IMeshTools_Parameters
from OCP.Interface import Interface_Static
from OCP.IFSelect import IFSelect_RetDone
from OCP.Message import Message, Message_Gravity
from OCP.Quantity import Quantity_Color, Quantity_TOC_sRGB
from OCP.STEPCAFControl import STEPCAFControl_Reader, STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_StepModelType
from OCP.TCollection import TCollection_ExtendedString as Text
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_Label
from OCP.TDocStd import TDocStd_Document
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED, TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS, TopoDS_Compound
from OCP.XCAFDoc import XCAFDoc_ColorType, XCAFDoc_DocumentTool, XCAFDoc_ShapeTool
from OCP.collections import Sequence_TDF_Label

for p in Message.DefaultMessenger_s().Printers():
    p.SetTraceLevel(Message_Gravity.Message_Fail)            # no transfer statistics on the screen
SURF = XCAFDoc_ColorType.XCAFDoc_ColorSurf


def subs(shape, kind):
    e, out = TopExp_Explorer(shape, kind), []
    while e.More():
        out.append(e.Current())
        e.Next()
    return out


def faces(shape):
    return subs(shape, TopAbs_FACE)


# --------------------------------------------------------------------------- STEP
def read_step(path):
    """[(names from the top down, solid in place, colour or None, {face index: colour})]"""
    doc = TDocStd_Document(Text("doc"))
    r = STEPCAFControl_Reader()
    Interface_Static.SetIVal_s("read.stepcaf.subshapes.name", 1)      # names of the solids inside a part
    r.SetColorMode(True)
    r.SetNameMode(True)
    if r.ReadFile(path) != IFSelect_RetDone or not r.Transfer(doc):
        raise IOError("cannot read " + path)
    st, ct = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()), XCAFDoc_DocumentTool.ColorTool_s(doc.Main())

    def name(lab):
        n = TDataStd_Name()
        return n.Get().ToExtString() if lab.IsAttribute(TDataStd_Name.GetID_s()) and lab.FindAttribute(TDataStd_Name.GetID_s(), n) else ""

    def colour(x, get):
        c = Quantity_Color()
        for t in (SURF, XCAFDoc_ColorType.XCAFDoc_ColorGen, XCAFDoc_ColorType.XCAFDoc_ColorCurv):
            if get(x, t, c):
                return tuple(round(v, 3) for v in c.Values(Quantity_TOC_sRGB))
        return None

    out = []

    def walk(lab, loc, path_):
        path_ = path_ + [name(lab)]
        if XCAFDoc_ShapeTool.IsReference_s(lab):
            to = TDF_Label()
            XCAFDoc_ShapeTool.GetReferredShape_s(lab, to)
            return walk(to, loc.Multiplied(XCAFDoc_ShapeTool.GetLocation_s(lab)), path_)
        if XCAFDoc_ShapeTool.IsAssembly_s(lab):
            seq = Sequence_TDF_Label()
            XCAFDoc_ShapeTool.GetComponents_s(lab, seq)
            for i in range(1, seq.Length() + 1):
                walk(seq.Value(i), loc, path_)
            return
        whole, seq = colour(lab, ct.GetColor_s), Sequence_TDF_Label()
        XCAFDoc_ShapeTool.GetSubShapes_s(lab, seq)
        named = [(XCAFDoc_ShapeTool.GetShape_s(seq.Value(i)), name(seq.Value(i))) for i in range(1, seq.Length() + 1)]
        named = [q for q in named if q[1]]
        for s in subs(XCAFDoc_ShapeTool.GetShape_s(lab), TopAbs_SOLID):
            n = next((m for q, m in named if q.IsSame(s)), "")
            fc = {i: colour(f, ct.GetColor) for i, f in enumerate(faces(s))}
            out.append((path_ + [n], s.Moved(loc), colour(s, ct.GetColor) or whole, {i: c for i, c in fc.items() if c}))

    roots = Sequence_TDF_Label()
    st.GetFreeShapes(roots)
    for i in range(1, roots.Length() + 1):
        walk(roots.Value(i), TopLoc_Location(), [])
    return out


def write_step(path, title, nodes):
    """nodes = [(reference, [(body name, solid, colour, {face index: colour}), ...]), ...]"""
    doc = TDocStd_Document(Text("doc"))
    st, ct = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()), XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    ink = lambda lab, c: ct.SetColor(lab, Quantity_Color(*c, Quantity_TOC_sRGB), SURF)
    label = lambda lab, n: TDataStd_Name.Set_s(lab, Text(n))
    root = st.NewShape()
    label(root, title)
    for ref, bodies in nodes:
        group, b = TopoDS_Compound(), BRep_Builder()
        b.MakeCompound(group)
        for _, s, _, _ in bodies:
            b.Add(group, s)
        lab = st.AddShape(group, False)
        label(lab, ref)
        for n, s, c, paint in bodies:
            q = st.AddSubShape(lab, s)
            label(q, n)
            ink(q, c)
            if paint:
                fs = faces(s)
                for i, k in paint.items():
                    ink(st.AddSubShape(lab, fs[i]), k)
        label(st.AddComponent(root, lab, TopLoc_Location()), ref)
    st.UpdateAssemblies()
    w = STEPCAFControl_Writer()
    Interface_Static.SetIVal_s("write.stepcaf.subshapes.name", 1)
    Interface_Static.SetIVal_s("write.surfacecurve.mode", 0)          # no doubled curves, half the file size
    Interface_Static.SetCVal_s("write.step.schema", "AP214IS")
    Interface_Static.SetCVal_s("write.step.unit", "MM")
    w.SetColorMode(True)
    w.SetNameMode(True)
    if not w.Transfer(doc, STEPControl_StepModelType.STEPControl_AsIs):
        raise IOError("STEP transfer failed")
    tmp = path + ".part"
    if w.Write(tmp) != IFSelect_RetDone:
        raise IOError("cannot write " + path)
    text = open(tmp, encoding="latin-1").read()
    os.remove(tmp)
    head, body = text.split("DATA;", 1)
    head = re.sub(r"FILE_NAME\(.*?\);", "FILE_NAME('%s','2026-12-25T00:00:00',(''),(''),'','','');" % os.path.basename(path), head, flags=re.S)     # same file every time, no names
    with open(path, "w", encoding="latin-1", newline="\n") as f:
        f.write(head + "DATA;" + body)


# --------------------------------------------------------------------------- triangles
def triangles(shape, lin, ang, least=0.0):
    """[(face index, points n x 3, triangles m x 3)] of a solid. lin = distance to the true shape, ang = angle between facets, least = shortest edge"""
    BRepTools.Clean_s(shape)                                          # else an older, finer mesh stays
    q = IMeshTools_Parameters()
    q.Deflection, q.Angle = lin, ang
    if least:
        q.MinSize = least
    BRepMesh_IncrementalMesh(shape, q)
    out = []
    for i, f in enumerate(faces(shape)):
        loc = TopLoc_Location()
        t = BRep_Tool.Triangulation_s(TopoDS.Face(f), loc)
        if t is None:
            continue
        m = loc.Transformation()
        n = t.NbNodes()
        v = np.array([[q.X(), q.Y(), q.Z()] for q in (t.Node(k) for k in range(1, n + 1))])
        R = np.array([[m.Value(r, c) for c in range(1, 5)] for r in range(1, 4)])
        v = v @ R[:, :3].T + R[:, 3]
        k = np.array([[q.Value(1), q.Value(2), q.Value(3)] for q in (t.Triangle(j) for j in range(1, t.NbTriangles() + 1))], int).reshape(-1, 3) - 1
        if f.Orientation() == TopAbs_REVERSED:
            k = k[:, ::-1]
        out.append((i, v, k))
    return out


def closed_mesh(shape, lin=.02, ang=.3, least=0.0):
    """(points, triangles, face index of each triangle) of a solid with shared corners"""
    vs, ts, fs, n = [], [], [], 0
    for i, v, t in triangles(shape, lin, ang, least):
        vs.append(v)
        ts.append(t + n)
        fs.append(np.full(len(t), i))
        n += len(v)
    v, t, f = np.vstack(vs), np.vstack(ts), np.concatenate(fs)
    u, inv = np.unique(np.round(v, 5), axis=0, return_inverse=True)
    t = inv.reshape(-1)[t]
    ok = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])
    return u, t[ok], f[ok]


def shade(v, t, crease=35.0):
    """normal for each corner of each triangle: the facets round the point that bend less than 'crease' degrees count, big ones more"""
    f = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    u = f / np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-12)
    order = np.argsort(t.reshape(-1), kind="stable")
    tri, point = order // 3, t.reshape(-1)[order]
    start = np.r_[0, np.flatnonzero(np.diff(point)) + 1]
    ring = np.diff(np.r_[start, len(point)])                          # corners that meet in a point
    k, first = np.repeat(ring, ring), np.repeat(start, ring)
    i = np.repeat(np.arange(len(point)), k)                           # all pairs of corners in a point
    j = np.repeat(first, k) + np.arange(len(i)) - np.repeat(np.cumsum(k) - k, k)
    ok = (u[tri[i]] * u[tri[j]]).sum(1) > np.cos(np.radians(crease))
    n = np.column_stack([np.bincount(order[i[ok]], f[tri[j[ok]], c], len(point)) for c in range(3)])
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


# --------------------------------------------------------------------------- GLB
class Glb:
    """glTF 2.0 with whole-number points (KHR_mesh_quantization, as in the models of the project page): metres, y up.
    One node holds the parts in board millimetres, z up. Each part stores its points in steps of STEP mm, so its node has that as scale"""
    STEP = .0025
    BLOCK = dict(POSITION=("<i2", 4, 5122), NORMAL=("i1", 4, 5120), TEXCOORD_0=("<u2", 2, 5123), INDEX=("<u2", 1, 5123))      # number type, numbers per row (filled up to 4 bytes), its glTF code

    def __init__(self, title, note):
        q = "KHR_mesh_quantization"
        self.j = dict(asset=dict(version="2.0", generator="electrical/stepper_board/3d/make_3d.py", copyright=note), extensionsUsed=[q], extensionsRequired=[q], scene=0, scenes=[dict(nodes=[0])],
                      nodes=[dict(name=title, children=[], rotation=[-.5 ** .5, 0, 0, .5 ** .5], scale=[.001] * 3)], meshes=[], materials=[], accessors=[],
                      bufferViews=[dict(buffer=0, byteStride=np.dtype(t).itemsize * n, target=34962) if n > 1 else dict(buffer=0, target=34963) for t, n, _ in self.BLOCK.values()])
        self.blocks, self.png, self.mats, self.tris = [bytearray() for _ in self.BLOCK], [], {}, 0

    def _rows(self, block, a, kind, **kw):
        """adds rows of numbers to one of the four data blocks"""
        i = list(self.BLOCK).index(block)
        dtype, wide, code = self.BLOCK[block]
        full = np.zeros((len(a), wide), dtype)
        full[:, :a.shape[1]] = a
        self.j["accessors"].append(dict(bufferView=i, byteOffset=len(self.blocks[i]), componentType=code, count=len(a), type=kind, **kw))
        self.blocks[i] += full.tobytes()
        return len(self.j["accessors"]) - 1

    def material(self, name, colour, metal, png=None):
        if name not in self.mats:
            lin = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in colour]
            p = dict(metallicFactor=.6 if metal else .05, roughnessFactor=.42 if metal else .6)
            if png:
                n = len(self.png)
                self.png.append(png)
                self.j.setdefault("images", []).append(dict(bufferView=len(self.BLOCK) + n, mimeType="image/png", name=name))
                self.j["samplers"] = [dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)]
                self.j.setdefault("textures", []).append(dict(source=n, sampler=0))
                p["baseColorTexture"] = dict(index=n)
            else:
                p["baseColorFactor"] = [round(c, 4) for c in lin] + [1]
            self.j["materials"].append(dict(name=name, pbrMetallicRoughness=p))
            self.mats[name] = len(self.j["materials"]) - 1
        return self.mats[name]

    def add(self, name, prims, extras):
        """prims = [(material number, corners n x 3 in mm, normals n x 3, uv n x 2 or None)], three corners in a row are a triangle"""
        out = []
        for m, v, n, uv in prims:
            p = np.round(v / self.STEP)
            both = np.hstack([p, np.round(n * 127)]).astype(int)
            _, first, t = np.unique(both, axis=0, return_index=True, return_inverse=True)          # same point and same normal: one corner
            t, p, q = t.reshape(-1, 3), both[first, :3], both[first, 3:]
            t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
            if abs(p).max() > 32767 or len(p) > 65535:
                raise ValueError("%s is too big for this file, use a larger STEP or coarser facets" % name)
            at = dict(POSITION=self._rows("POSITION", p, "VEC3", min=p.min(0).tolist(), max=p.max(0).tolist()), NORMAL=self._rows("NORMAL", q, "VEC3", normalized=True))
            if uv is not None:
                at["TEXCOORD_0"] = self._rows("TEXCOORD_0", np.round(np.clip(uv[first], 0, 1) * 65535), "VEC2", normalized=True)
            out.append(dict(attributes=at, indices=self._rows("INDEX", t.reshape(-1, 1), "SCALAR"), material=m))
            self.tris += len(t)
        self.j["meshes"].append(dict(name=name, primitives=out))
        self.j["nodes"].append(dict(name=name, mesh=len(self.j["meshes"]) - 1, scale=[self.STEP] * 3, extras=extras))
        self.j["nodes"][0]["children"].append(len(self.j["nodes"]) - 1)

    def save(self, path):
        self.j["bufferViews"] += [dict(buffer=0) for _ in self.png]
        data = bytearray()
        for view, raw in zip(self.j["bufferViews"], self.blocks + self.png):
            view.update(byteOffset=len(data), byteLength=len(raw))
            data += raw + b"\0" * (-len(raw) % 4)
        self.j["buffers"] = [dict(byteLength=len(data))]
        js = json.dumps(self.j, separators=(",", ":")).encode()
        js += b" " * (-len(js) % 4)
        with open(path, "wb") as f:
            f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(data)))
            f.write(struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(data), b"BIN\0") + data)
