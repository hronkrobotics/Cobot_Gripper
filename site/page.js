// Fills index.html from data/config.json (names, addresses) and data/facts.json (numbers and short texts), then starts drawings and 3D model.
const $ = (s, e = document) => e.querySelector(s), $$ = (s, e = document) => [...e.querySelectorAll(s)];
const get = async (f) => { const r = await fetch(new URL(f, import.meta.url)); if (!r.ok) throw new Error(`${f}: ${r.status}`); return r.json(); };
const el = (tag, attrs = {}, ...kids) => { const e = document.createElement(tag); for (const k in attrs) if (attrs[k] != null) k === "html" ? (e.innerHTML = attrs[k]) : e.setAttribute(k, attrs[k]); e.append(...kids.filter((k) => k != null)); return e; };
const SIDES = ["link", "rail"];

let config, facts;
// an entry of "numbers" with its unit: 1.26 kg, C$1,062
export const number = (n, v) => { const t = typeof v !== "number" ? String(v ?? "?") : v.toLocaleString("en-US", n.digits == null ? {} : { minimumFractionDigits: n.digits, maximumFractionDigits: n.digits }); return n.unit?.endsWith("$") ? n.unit + t : `${t} ${n.unit || ""}`.trim(); };
// "mass.link" -> "1.26 kg", "rail.name" -> "OLGA Rail". Texts can hold {mass.link} and so on.
export function value(path) {
  const at = path.split("."), walk = (o) => at.reduce((q, k) => q?.[k], o);
  const n = facts.numbers[at[0]];
  if (n && SIDES.includes(at[1])) return number(n, n[at[1]]);
  const v = walk(config) ?? walk(facts);
  if (v == null) console.warn("no value for", path);
  return typeof v === "string" ? fill(v) : v == null ? "" : String(v);
}
export const fill = (s) => String(s ?? "").replace(/\{([\w.]+)\}/g, (_, p) => value(p));
const repo = (path) => { const file = /\.\w+$/.test(path); return `${config.repo}/${file ? "blob" : "tree"}/${config.branch}/${path}`; };
const link = (to) => (to === "repo" ? config.repo : to === "author" ? config.author.url : repo(to));

function texts() {
  document.title = `${config.title}, ${config.long}`;
  for (const e of $$("[data-t]")) e.textContent = value(e.dataset.t);
  for (const e of $$("[data-to]")) e.href = link(e.dataset.to);
  for (const e of $$("[data-list]")) e.replaceChildren(...e.dataset.list.split(".").reduce((o, k) => o[k], facts).map((t) => el("li", {}, fill(t))));
  for (const e of $$("[data-cards]")) e.replaceChildren(...facts[e.dataset.cards].map((c) => el("div", {}, el("h3", {}, fill(c.title)), el("p", {}, fill(c.text)))));
  for (const e of $$("[data-notes]")) e.replaceChildren(...facts[e.dataset.notes].map((c) => el("li", {}, el("strong", {}, fill(c.title)), " " + fill(c.text))));
  for (const e of $$("[data-links]")) e.replaceChildren(...facts[e.dataset.links].map((c) => el("li", {}, el("a", { href: c.href || repo(c.path || c.link) }, fill(c.title)), el("span", {}, fill(c.text)))));
  for (const e of $$("[data-pic]")) { // a picture that is not made yet leaves no hole
    const p = facts.pictures[e.dataset.pic], img = el("img", { alt: p.alt, loading: "lazy", width: p.width, height: p.height });
    img.addEventListener("error", () => { e.hidden = true; }); img.src = p.src;
    e.replaceChildren(img, el("figcaption", {}, fill(p.caption)));
  }
  if (config.license) $("#license").replaceChildren(el("a", { href: repo("LICENSE") }, config.license + " license"), ". ");
}

const heads = (first, cls = "") => el("tr", {}, first, ...SIDES.map((s) => el("th", { scope: "col", class: `${cls} g-${s}`.trim() }, el("span", { class: "key", "aria-hidden": "true" }), config[s].short)));
function tables() {
  const N = facts.numbers;
  $("#hero-facts").replaceChildren(...facts.hero.map((k) => { const n = N[k], [a, b] = SIDES.map((s) => number(n, n[s])); return el("div", {}, el("dt", {}, fill(n.label)), el("dd", {}, ...(a === b ? [`${a}, both`] : [el("span", {}, `${a} ${config[SIDES[0]].short},`), " ", el("span", {}, `${b} ${config[SIDES[1]].short}`)]))); }));
  const cell = (n, s) => el("td", { class: "g-" + s }, number(n, n[s]), el("span", { class: "meter", style: `width:${(100 * n[s]) / Math.max(...SIDES.map((q) => n[q]))}%` }));
  $("#versus").replaceChildren(
    el("thead", {}, heads(el("td", {}))),
    el("tbody", {}, ...facts.table.map((k) => el("tr", {}, el("th", { scope: "row" }, fill(N[k].label), N[k].text ? el("small", {}, fill(N[k].text)) : null), ...SIDES.map((s) => cell(N[k], s))))));
  const C = facts.cost, money = (v) => v.toLocaleString("en-US"), row = (t, ...v) => el("tr", {}, el("th", { scope: "row" }, fill(t)), ...v.map((q) => el("td", { class: "num" }, q)));
  $("#cost-table").replaceChildren(
    el("thead", {}, heads(el("th", { scope: "col" }, C.currency), "num")),
    el("tbody", {}, ...C.rows.map((r) => row(r.label, ...SIDES.map((s) => money(r[s]))))), el("tfoot", {}, row("Total", ...SIDES.map((s) => money(facts.numbers.cost_all[s])))));
}

// ---- charts: "bars" (two bars for every entry of "numbers"), "lines" (over x), "image", "empty" (only a line in the list "Still to come")
const legend = () => el("ul", { class: "legend inline" }, ...SIDES.map((s) => el("li", { class: "g-" + s }, el("span", { class: "key", "aria-hidden": "true" }), config[s].short)));
const dataTable = (c) => el("details", {}, el("summary", {}, "Numbers"), el("table", {}, el("thead", {}, el("tr", {}, el("th", {}, c.xlabel), ...SIDES.map((s) => el("th", { class: "num" }, config[s].short)))), el("tbody", {}, ...c.x.map((x, i) => el("tr", {}, el("th", { scope: "row" }, String(x)), ...SIDES.map((s) => el("td", { class: "num" }, number(c, c[s][i]))))))));
function bars(c) {
  const list = c.numbers.map((k) => facts.numbers[k]), top = Math.max(...list.flatMap((n) => SIDES.map((s) => n[s]))), box = el("div", {});
  list.forEach((n, i) => { box.append(el("p", { class: "group" }, fill(c.names?.[i] || n.label))); for (const s of SIDES) box.append(el("div", { class: "hbar g-" + s }, el("span", {}, config[s].short), el("span", {}, el("i", { style: `width:${(100 * n[s]) / top}%` })), el("b", {}, number(n, n[s])))); });
  return [box];
}
function lines(c) {
  const W = 560, H = 310, L = 40, R = 58, T = 14, B = 60, NS = "http://www.w3.org/2000/svg", all = SIDES.flatMap((s) => c[s]);
  const points = (s) => { const p = c.x.map((x, k) => [x, c[s][k]]), d = c.drop?.[s]; if (d) p.splice(-1, 0, d, [d[0], c[s].at(-1)]); return p; }; // drop: up to this x the motor helps, then the last value counts
  const rough = Math.max(...all) / 4, p = 10 ** Math.floor(Math.log10(rough)), step = [1, 2, 2.5, 5, 10].map((k) => k * p).find((k) => k >= rough), top = step * Math.ceil(Math.max(...all) / step);
  const x0 = c.x[0], x1 = c.x.at(-1), X = (v) => L + ((v - x0) / (x1 - x0)) * (W - L - R), Y = (v) => H - B - (v / top) * (H - T - B);
  const svg = document.createElementNS(NS, "svg"); svg.setAttribute("viewBox", `0 0 ${W} ${H}`); svg.setAttribute("role", "img"); svg.setAttribute("aria-label", `${fill(c.title)}. The numbers are in the table below.`);
  const add = (t, a, s) => { const e = document.createElementNS(NS, t); for (const k in a) e.setAttribute(k, a[k]); if (s != null) e.textContent = s; svg.append(e); return e; };
  for (let v = 0; v <= top + 1e-9; v += step) { add("line", { x1: L, x2: W - R, y1: Y(v), y2: Y(v), class: v ? "grid" : "axis" }); add("text", { x: L - 8, y: Y(v) + 5, "text-anchor": "end" }, +v.toFixed(3)); }
  for (const v of c.x) add("text", { x: X(v), y: H - B + 23, "text-anchor": "middle" }, v);
  add("text", { x: (L + W - R) / 2, y: H - 6, "text-anchor": "middle" }, c.xlabel);
  const ends = SIDES.map((s) => Y(c[s].at(-1))), gap = 24 - Math.abs(ends[0] - ends[1]), low = ends[0] > ends[1] ? 0 : 1; // names at the right end never touch
  SIDES.forEach((s, i) => { const g = "g-" + s; add("path", { class: "line " + g, d: points(s).map(([x, v], k) => `${k ? "L" : "M"}${X(x)} ${Y(v)}`).join("") }); add("circle", { class: "dot " + g, r: 5, cx: X(x1), cy: ends[i] }); add("text", { class: "name", x: X(x1) + 11, y: ends[i] + 5 + (gap > 0 ? (i === low ? gap / 2 : -gap / 2) : 0) }, config[s].short); });
  const cross = add("line", { class: "cross", y1: T, y2: H - B, visibility: "hidden" }), dots = SIDES.map((s) => add("circle", { class: "dot g-" + s, r: 5, visibility: "hidden" })), box = el("div", { style: "position:relative" }), tip = el("div", { class: "tip", hidden: "" });
  const show = (i) => { const on = i != null; [cross, ...dots].forEach((e) => e.setAttribute("visibility", on ? "visible" : "hidden")); tip.hidden = !on; if (!on) return;
    cross.setAttribute("x1", X(c.x[i])); cross.setAttribute("x2", X(c.x[i])); dots.forEach((d, k) => { d.setAttribute("cx", X(c.x[i])); d.setAttribute("cy", Y(c[SIDES[k]][i])); });
    tip.replaceChildren(`${c.xlabel}: ${c.x[i]}`, ...SIDES.flatMap((s) => [el("br"), `${config[s].short} ${number(c, c[s][i])}`])); const f = X(c.x[i]) / W; tip.style.left = f * 100 + "%"; tip.style.top = "0"; tip.style.transform = `translateX(${f > 0.5 ? "calc(-100% - 12px)" : "12px"})`; };
  svg.addEventListener("pointermove", (e) => { const q = svg.getBoundingClientRect(), v = x0 + ((((e.clientX - q.left) / q.width) * W - L) / (W - L - R)) * (x1 - x0); show(c.x.reduce((b, x, i) => (Math.abs(x - v) < Math.abs(c.x[b] - v) ? i : b), 0)); });
  svg.addEventListener("pointerleave", () => show(null));
  box.append(svg, tip); return [box];
}
function charts() {
  $("#charts").replaceChildren(...facts.charts.filter((c) => c.type !== "empty").map((c) => {
    const f = el("figure", { class: "chart", id: "chart-" + c.id }, el("h3", {}, fill(c.title)), el("p", {}, fill(c.text)));
    if (c.type === "bars") f.append(...bars(c));
    else if (c.type === "lines") f.append(legend(), ...lines(c), dataTable(c));
    else f.append(el("img", { src: c.src, alt: c.alt || "", loading: "lazy", width: c.width, height: c.height }));
    if (c.source) f.append(el("p", { class: "source" }, fill(c.source) + ".")); return f;
  }));
  const later = facts.charts.filter((c) => c.type === "empty");
  if (later.length) $("#later").replaceChildren(el("h3", {}, "Still to come"), el("ul", { class: "files" }, ...later.map((c) => el("li", {}, el("strong", {}, fill(c.title)), el("span", {}, fill(c.text))))));
}

try {
  [config, facts] = await Promise.all([get("data/config.json"), get("data/facts.json")]);
  texts(); tables(); charts();
  if (location.hash && !document.documentElement.classList.contains("shot")) $(location.hash)?.scrollIntoView();
  for (const g of SIDES) get(`data/${g}.json`).then((d) => { if (d.sample || facts.draft) $(`.pair .g-${g} figcaption`).append(el("p", { class: "sample" }, "An older model. The final one comes later.")); }).catch(() => {});
  import("./mechanisms.js").then((m) => m.start()).then((m) => { window.drawings = m; }).catch((e) => { console.warn("no line drawings:", e.message); for (const q of $$(".mech svg, #mech-play")) q.style.display = "none"; });
  import("./viewer.js").then((m) => m.start({ ...config, draft: facts.draft }));
} catch (e) {
  console.error(e);
  if (location.protocol === "file:") document.querySelector("main").prepend(el("p", { class: "wrap note" }, "Open this page through a small web server, see site/README.md. Browsers do not load data files from the disk."));
}
