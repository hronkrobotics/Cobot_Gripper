// Fills index.html from data/config.json (names, addresses), data/facts.json (numbers and short texts) and data/results.json (tests, see results.js), then starts drawings and 3D model.
import { results } from "./results.js";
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

// ---- the bars beside the cost table: two bars for every entry of "numbers"
function costChart() {
  const c = facts.cost.chart, all = c.numbers.map((k) => facts.numbers[k]), top = Math.max(...all.flatMap((n) => SIDES.map((s) => n[s])));
  const f = el("figure", { class: "chart", id: "cost-chart" }, el("h3", {}, fill(c.title)), el("p", {}, fill(c.text)));
  f.append(el("div", { class: "ways" }, ...all.map((n) => el("div", {}, el("p", { class: "group" }, fill(n.label)), ...SIDES.map((s) => el("div", { class: "hbar g-" + s }, el("span", {}, config[s].short), el("span", {}, el("i", { style: `width:${(100 * n[s]) / top}%` })), el("b", {}, number(n, n[s]))))))));
  f.append(el("p", { class: "source" }, fill(c.source) + ".")); $("#cost-chart").replaceWith(f);
}

try {
  let tests;
  [config, facts, tests] = await Promise.all([get("data/config.json"), get("data/facts.json"), get("data/results.json").catch((e) => console.warn(e.message))]);
  texts(); tables(); costChart();
  try { results(tests, config, repo); } catch (e) { console.error(e); } // a mistake in one chart must not stop the 3D model
  if (location.hash && !document.documentElement.classList.contains("shot")) $(location.hash)?.scrollIntoView();
  for (const g of SIDES) get(`data/${g}.json`).then((d) => { if (d.sample || facts.draft) $(`.pair .g-${g} figcaption`).append(el("p", { class: "sample" }, "An older model. The final one comes later.")); }).catch(() => {});
  import("./mechanisms.js").then((m) => m.start()).then((m) => { window.drawings = m; }).catch((e) => { console.warn("no line drawings:", e.message); for (const q of $$(".mech svg, #mech-play")) q.style.display = "none"; });
  import("./viewer.js").then((m) => m.start({ ...config, draft: facts.draft }));
} catch (e) {
  console.error(e);
  if (location.protocol === "file:") document.querySelector("main").prepend(el("p", { class: "wrap note" }, "Open this page through a small web server, see site/README.md. Browsers do not load data files from the disk."));
}
