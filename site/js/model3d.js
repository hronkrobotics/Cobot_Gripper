// What the exploded view (exploded.js) and the build guide (viewer.js) share: data, words about a part, the 3D model and its motion.
// CAD axes: x along the way of the fingers, y to the front, z up, in mm. The scene has y up.
export const HANDS = ["link", "rail"];
export const at = (f) => new URL("../" + f, import.meta.url).href;
export const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
export const mix = (a, b, k) => a + (b - a) * k;
export const el = (tag, a = {}, ...kids) => {
  const e = document.createElement(tag);
  for (const k in a) if (a[k] != null && a[k] !== false) k.startsWith("on") ? e.addEventListener(k.slice(2), a[k]) : e.setAttribute(k, a[k] === true ? "" : a[k]);
  e.append(...kids.filter((k) => k != null && k !== ""));
  return e;
};

const kept = {};
export const load = (f) => (kept[f] ??= fetch(at(f)).then((r) => { if (!r.ok) throw new Error(`${f}: ${r.status}`); return r.json(); }));
export const three = () => import("../vendor/three.bundle.js");
export function style(f = "css/three.css") { if (![...document.styleSheets].some((s) => s.href?.split("?")[0].endsWith("/" + f))) document.head.append(el("link", { rel: "stylesheet", href: at(f) })); }

// ---- words about a part
export const plain = (p) => p.name.replace(/\u00a0/g, " ").replace(/ (Left|Right)$/, "");
export const grams = (p) => (p.g < 10 ? +p.g.toFixed(1) : Math.round(p.g)) + "\u00a0g";
export const how = (p) => p.id === "Board" ? "You solder it yourself, as a PCB or on perfboard" : p.made === "printed" ? `3D printed in ${p.mat.replace(/, printed(, soft)?/, (m, s) => (s ? ", a soft plastic" : ""))}` : p.made === "machined" ? `${p.mat}, cut by a shop` : p.mat ? `Bought, ${p.mat.toLowerCase().replace("pom", "POM")}` : "Bought";
export const price = (p, n = p.n) => p.cad == null ? "" : `${p.made === "machined" ? "Estimate: " : "About "}C$${p.cad < 20 ? p.cad.toFixed(2) : Math.round(p.cad)}${n > 1 ? " each" : ""}${p.pack > 1 ? `, sold in packs of ${p.pack}` : ""}`;
export const github = (conf, f) => `${conf.repo}/blob/${conf.branch}/${f}`;
export function links(conf, p) {
  const F = p.files || {}, git = (f) => github(conf, f);
  return [F.stl && [git(F.stl), "Print file"], F.drawing && [git(F.drawing), "Drawing"], F.step && [git(F.step), "STEP file"], F.page && [git(F.page), "About the board"], p.buy && [p.buy, p.made === "machined" ? `Order at ${p.shop}` : `Buy at ${p.shop}`]]
    .filter(Boolean).map(([href, t]) => el("a", { href, target: "_blank", rel: "noopener" }, t));
}

// ---- the model: one mesh for every part, grouped by what moves together
/** value of a list with even spacing at place t, smooth curve through all points */
export function curve(a, t) {
  const n = a.length - 1, i = clamp(Math.floor(t), 0, n - 1), f = t - i, p = a[i], q = a[i + 1], o = i ? a[i - 1] : 2 * p - q, r = i + 2 <= n ? a[i + 2] : 2 * q - p;
  return p + 0.5 * f * (q - o + f * (2 * o - 5 * p + 4 * q - r + f * (3 * (p - q) + r - o)));
}
const models = {};
export function model(T, hand) {
  return (models[hand] ??= (async () => {
    const d = await load(`data/${hand}.json`), f = await new T.GLTFLoader().setMeshoptDecoder(T.MeshoptDecoder).loadAsync(at(`models/${hand}.glb`) + `?v=${d.version}`);
    const top = f.scene.children[0], m = { T, hand, d, top, mats: new Map(), items: [], groups: [] }, nodes = [];
    top.scale.setScalar(1);                                // the file is in metres, mm are handy here
    top.traverse((o) => { if (o.isMesh) nodes[o.userData.i] = o; });
    d.items.forEach(([part, group, step, ...away], i) => {
      const o = nodes[i]; if (!m.mats.has(o.material)) m.mats.set(o.material, o.material.color.clone());
      o.userData.item = i; m.groups[group] = o.parent; m.items.push({ o, part, step, away, group: d.groups[group].name, mat: o.material, home: o.position.clone() });
    });
    m.groups.forEach((o, k) => { const q = d.groups[k]; o.userData.path = { ...q, q0: new T.Quaternion(...q.q), axis: q.axis && new T.Vector3(...q.axis), turn: new T.Quaternion() }; });
    return m;
  })());
}
/** puts every moving group where it stands at this opening in mm */
export function pose(m, open) {
  const O = m.d.open, t = ((open - O[0]) / (O.at(-1) - O[0])) * (O.length - 1);
  for (const o of m.groups) {
    const p = o.userData.path;
    o.position.set(p.x ? curve(p.x, t) : p.pos[0], p.y ? curve(p.y, t) : p.pos[1], p.z ? curve(p.z, t) : p.pos[2]);
    if (p.sx || p.sy || p.sz) o.scale.set(p.sx ? curve(p.sx, t) : 1, p.sy ? curve(p.sy, t) : 1, p.sz ? curve(p.sz, t) : 1);        // springs get longer
    if (p.deg) o.quaternion.copy(p.turn.setFromAxisAngle(p.axis, (curve(p.deg, t) * Math.PI) / 180)).multiply(p.q0);
  }
}
/** dark plastic gets a little lighter, so that its shape can be read on both backgrounds */
export function tint(m, dark) {
  for (const [mat, base] of m.mats) {
    const q = { h: 0, s: 0, l: 0 }; base.getHSL(q); mat.color.copy(base);
    if (q.l < 0.06) mat.color.setHSL(q.h, q.s * 0.6, (dark ? 0.055 : 0.022) + q.l * 0.6);
    mat.roughness = mat.metalness > 0.3 ? 0.34 : 0.55;
  }
}
export const world = (T, [x, y, z]) => new T.Vector3(x, z, -y);       // CAD to scene
