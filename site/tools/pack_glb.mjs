// Called by export_site_data.py: raw meshes in, one small GLB out (mesh thinning, normals, 14 bit positions, meshopt compression).
import { openSync, readSync, readFileSync, writeFileSync } from "node:fs";
import { MeshoptEncoder as Enc } from "../vendor/meshopt_encoder.mjs";
import { MeshoptSimplifier as Simp } from "../vendor/meshopt_simplifier.mjs";
await Enc.ready; await Simp.ready;

const job = JSON.parse(readFileSync(process.argv[2], "utf8"));
const fd = openSync(job.raw, "r");
const read = (at, bytes) => { const b = Buffer.alloc(bytes); readSync(fd, b, 0, bytes, at); return b.buffer.slice(b.byteOffset, b.byteOffset + bytes); };
const raw = job.parts.map((p) => ({ pos: new Float32Array(read(p.v[0], p.v[1] * 12)), idx: new Uint32Array(read(p.t[0], p.t[1] * 12)) }));
const CREASE = Math.cos((32 * Math.PI) / 180);

// Normals: every corner takes the faces round its point that bend less than 32 degrees from its own face, big faces count more.
// So flat faces stay flat, round ones look round and edges stay sharp.
function shade(pos, idx) {
  const nt = idx.length / 3, nv = pos.length / 3, fn = new Float32Array(nt * 3), w = new Float32Array(nt);
  for (let t = 0; t < nt; t++) {
    const [a, b, c] = [idx[3 * t] * 3, idx[3 * t + 1] * 3, idx[3 * t + 2] * 3];
    const ux = pos[b] - pos[a], uy = pos[b + 1] - pos[a + 1], uz = pos[b + 2] - pos[a + 2], vx = pos[c] - pos[a], vy = pos[c + 1] - pos[a + 1], vz = pos[c + 2] - pos[a + 2];
    const x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx, l = Math.hypot(x, y, z);
    w[t] = l; if (l > 0) { fn[3 * t] = x / l; fn[3 * t + 1] = y / l; fn[3 * t + 2] = z / l; }
  }
  const start = new Uint32Array(nv + 1); for (const i of idx) start[i + 1]++;
  for (let i = 0; i < nv; i++) start[i + 1] += start[i];
  const fill = start.slice(), ring = new Uint32Array(idx.length);
  for (let k = 0; k < idx.length; k++) ring[fill[idx[k]]++] = (k / 3) | 0;
  const seen = new Map(), P = [], N = [], out = new Uint32Array(idx.length);
  for (let k = 0; k < idx.length; k++) {
    const t = (k / 3) | 0, i = idx[k], nx = fn[3 * t], ny = fn[3 * t + 1], nz = fn[3 * t + 2]; let x = 0, y = 0, z = 0;
    for (let j = start[i]; j < start[i + 1]; j++) {
      const q = ring[j]; if (fn[3 * q] * nx + fn[3 * q + 1] * ny + fn[3 * q + 2] * nz < CREASE) continue;
      x += fn[3 * q] * w[q]; y += fn[3 * q + 1] * w[q]; z += fn[3 * q + 2] * w[q];
    }
    const l = Math.hypot(x, y, z) || 1; x /= l; y /= l; z /= l;
    const key = `${i},${Math.round(x * 90)},${Math.round(y * 90)},${Math.round(z * 90)}`;
    let v = seen.get(key);
    if (v === undefined) { v = P.length / 3; seen.set(key, v); P.push(pos[3 * i], pos[3 * i + 1], pos[3 * i + 2]); N.push(x, y, z); }
    out[k] = v;
  }
  return { P: new Float32Array(P), N: new Float32Array(N), I: out };
}

function build(err) {
  const bin = [], views = [], accessors = [], meshes = [], fit = []; let size = 0, plain = 0, tris = 0;
  const view = (data, count, stride, mode, filter, target) => {
    const b = Enc.encodeGltfBuffer(data, count, stride, mode, 0);
    while (size % 4) { bin.push(Buffer.alloc(1)); size++; }
    while (plain % 4) plain++;
    const ext = { buffer: 0, byteOffset: size, byteLength: b.length, byteStride: stride, count, mode }; if (filter) ext.filter = filter;
    const v = { buffer: 1, byteOffset: plain, byteLength: count * stride, target, extensions: { EXT_meshopt_compression: ext } }; if (mode === "ATTRIBUTES") v.byteStride = stride;
    views.push(v); bin.push(Buffer.from(b)); size += b.length; plain += count * stride;
    return views.length - 1;
  };
  raw.forEach((m, k) => {
    let idx = m.idx;
    if (idx.length > 300) idx = Simp.simplify(idx, m.pos, 3, 0, err, ["ErrorAbsolute"])[0];
    let { P, N, I } = shade(m.pos, idx);
    const [remap, n] = Enc.reorderMesh(I, true, true);
    const lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
    for (let i = 0; i < P.length; i++) { lo[i % 3] = Math.min(lo[i % 3], P[i]); hi[i % 3] = Math.max(hi[i % 3], P[i]); }
    const s = Math.max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]) / 16383 || 1;
    const q = new Uint16Array(n * 4), f = new Float32Array(n * 4), top = [0, 0, 0];
    remap.forEach((to, from) => {
      if (to >= n) return;
      for (let c = 0; c < 3; c++) { const v = Math.round((P[3 * from + c] - lo[c]) / s); q[4 * to + c] = v; top[c] = Math.max(top[c], v); f[4 * to + c] = N[3 * from + c]; }
    });
    const wide = n > 65535, ind = wide ? new Uint32Array(I) : new Uint16Array(I);
    const vp = view(new Uint8Array(q.buffer), n, 8, "ATTRIBUTES", null, 34962), vn = view(Enc.encodeFilterOct(f, n, 4, 8), n, 4, "ATTRIBUTES", "OCTAHEDRAL", 34962);
    const vi = view(new Uint8Array(ind.buffer), ind.length, wide ? 4 : 2, "TRIANGLES", null, 34963);
    const a = accessors.push({ bufferView: vp, componentType: 5123, count: n, type: "VEC3", min: [0, 0, 0], max: top }, { bufferView: vn, componentType: 5120, normalized: true, count: n, type: "VEC3" }, { bufferView: vi, componentType: wide ? 5125 : 5123, count: ind.length, type: "SCALAR" });
    const key = JSON.stringify([job.parts[k].col, job.parts[k].metal]); let mat = mats.findIndex((x) => x.key === key); if (mat < 0) mat = mats.push({ key, ...job.parts[k] }) - 1;
    meshes.push({ name: job.parts[k].name, primitives: [{ attributes: { POSITION: a - 3, NORMAL: a - 2 }, indices: a - 1, material: mat }] });
    fit.push({ lo, s }); tris += ind.length / 3;
  });
  return { bin, size, plain, views, accessors, meshes, fit, tris };
}
const lin = (c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4), short = (v, n = 6) => +v.toFixed(n);
const turn = ([x, y, z, w], v) => { // v turned by a quaternion
  const [a, b, c] = [2 * (y * v[2] - z * v[1]), 2 * (z * v[0] - x * v[2]), 2 * (x * v[1] - y * v[0])];
  return [v[0] + w * a + y * c - z * b, v[1] + w * b + z * a - x * c, v[2] + w * c + x * b - y * a];
};
let mats = [], glb;
for (const err of [0.02, 0.04, 0.07, 0.12, 0.2, 0.35]) {
  mats = [];
  const m = build(err);
  const g = {
    asset: { version: "2.0", generator: "Cobot Gripper site exporter" }, extensionsUsed: ["KHR_mesh_quantization", "EXT_meshopt_compression"], extensionsRequired: ["KHR_mesh_quantization", "EXT_meshopt_compression"],
    scene: 0, scenes: [{ nodes: [0] }], nodes: [{ name: job.name, rotation: [-Math.SQRT1_2, 0, 0, Math.SQRT1_2], scale: [0.001, 0.001, 0.001], children: job.groups.map((_, i) => i + 1) }],
    meshes: m.meshes, accessors: m.accessors, bufferViews: m.views, buffers: [{ byteLength: m.size }, { byteLength: m.plain, extensions: { EXT_meshopt_compression: { fallback: true } } }],
    materials: mats.map((x) => ({ pbrMetallicRoughness: { baseColorFactor: [...x.col.map((c) => short(lin(c), 4)), 1], metallicFactor: x.metal ? 0.6 : 0.05, roughnessFactor: x.metal ? 0.42 : 0.6 } })),
  };
  for (const x of job.groups) g.nodes.push({ name: x.name, translation: x.t, rotation: x.q, ...(x.s.some((v) => v !== 1) ? { scale: x.s } : {}), children: [] });
  job.items.forEach((x, i) => { // the node also undoes the 14 bit scaling of its mesh
    const { lo, s } = m.fit[x.part], f = x.flip ? -1 : 1, d = turn(x.q, [f * lo[0], lo[1], lo[2]]);
    g.nodes[x.group + 1].children.push(g.nodes.length);
    g.nodes.push({ name: job.parts[x.part].name, mesh: x.part, translation: d.map((v, c) => short(v + x.t[c], 4)), rotation: x.q, scale: [short(f * s, 9), short(s, 9), short(s, 9)], extras: { i } });
  });
  for (const n of g.nodes) if (n.children && !n.children.length) delete n.children;
  let j = Buffer.from(JSON.stringify(g)); j = Buffer.concat([j, Buffer.alloc((4 - (j.length % 4)) % 4, 32)]);
  const b = Buffer.concat([...m.bin, Buffer.alloc((4 - (m.size % 4)) % 4)]);
  g.buffers[0].byteLength = m.size;
  const head = Buffer.alloc(20); head.write("glTF"); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + j.length + b.length, 8); head.writeUInt32LE(j.length, 12); head.write("JSON", 16);
  const mid = Buffer.alloc(8); mid.writeUInt32LE(b.length, 0); mid.write("BIN\0", 4);
  glb = Buffer.concat([head, j, mid, b]);
  console.log(`   model: ${raw.reduce((n, x) => n + x.idx.length / 3, 0)} triangles thinned to ${m.tris} (within ${err} mm), ${(glb.length / 1e6).toFixed(2)} MB`);
  if (glb.length < job.max) break;
}
writeFileSync(job.out, glb);
