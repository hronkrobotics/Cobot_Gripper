// The section "Tests and results": draws data/results.json, which python tools/results.py writes. No number is typed here.
// Mouse, finger and keyboard show the same thing: point at a row or a line, tap it, or go there with Tab and use the arrow keys. Escape closes the box.
const NS = "http://www.w3.org/2000/svg";
const el = (tag, attrs = {}, ...kids) => { const e = document.createElement(tag); for (const k in attrs) if (attrs[k] != null) e.setAttribute(k, attrs[k]); e.append(...kids.filter((k) => k != null && k !== "")); return e; };
const list = (a) => (a.length < 2 ? a.join("") : `${a.slice(0, -1).join(", ")} and ${a.at(-1)}`);
const day = (d) => new Date(d + "T12:00").toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric" });
const at = (p, x) => { const i = p.findIndex((q) => q[0] >= x); if (i < 1) return (i ? p.at(-1) : p[0])[1]; const [a, u] = p[i - 1], [b, v] = p[i]; return b > a ? u + ((v - u) * (x - a)) / (b - a) : v; }; // value between two points of a table

const nb = (t) => String(t).replace(/(\d) (?=(mm|N|MPa|kg|g|s|%)(?![\w]))/g, "$1\u00a0"); // a number stays with its unit

let config, repo;
const long = (h) => (h === "same" ? "" : config[h].name), short = (h) => (h === "same" ? "" : config[h].short);
const key = () => el("span", { class: "key", "aria-hidden": "true" });
const record = (c, text) => el("a", { href: `${repo(c.page)}#${c.anchor}` }, text);

// ---- the box with the values
function tipBox(plot) {
  const tip = el("div", { class: "tip", role: "status", hidden: "" });
  plot.append(tip);
  return {
    hide() { tip.hidden = true; },
    show(head, rows, place) { // rows: [hand, value, words]. The value comes first, in bold
      tip.replaceChildren(el("p", {}, head), ...rows.map(([h, v, w]) => el("p", { class: h ? "g-" + h : null }, h ? el("i", { "aria-hidden": "true" }) : null, el("b", {}, v), " " + w)));
      tip.hidden = false; tip.style.left = tip.style.top = "0";
      const [x, y] = place(tip.offsetWidth, tip.offsetHeight);
      tip.style.left = `${Math.max(0, Math.min(x, plot.clientWidth - tip.offsetWidth))}px`; tip.style.top = `${y}px`;
    },
  };
}

// ---- rows of dots and bars: plain HTML, so the letters keep their size on a phone
function rowList(plot, rows, label, tell) {
  const tip = tipBox(plot), box = el("ul", { class: "rows", "aria-label": label }), items = rows.map((r) => el("li", { tabindex: "-1" }, ...r.parts));
  const show = (i) => { const [head, lines] = tell(i), e = items[i]; items.forEach((q) => q.classList.toggle("on", q === e)); tip.show(head, lines, () => [e.offsetWidth * 0.12, e.offsetTop + e.offsetHeight + 2]); };
  const hide = () => { items.forEach((q) => q.classList.remove("on")); tip.hide(); };
  const rest = () => { const i = items.indexOf(document.activeElement); i < 0 ? hide() : show(i); };
  items[0].tabIndex = 0;
  items.forEach((e, i) => {
    const [head, lines] = tell(i);
    e.setAttribute("aria-label", `${head}: ${lines.map(([h, v, w]) => [h && long(h), v, w].filter(Boolean).join(" ")).join(", ")}`);
    e.addEventListener("pointerenter", (q) => { if (q.pointerType === "mouse") show(i); });
    e.addEventListener("pointerleave", (q) => { if (q.pointerType === "mouse") rest(); });
    e.addEventListener("click", () => { e.focus({ preventScroll: true }); show(i); });
    e.addEventListener("focus", () => { items.forEach((q) => { q.tabIndex = q === e ? 0 : -1; }); show(i); });
    e.addEventListener("blur", hide);
    e.addEventListener("keydown", (q) => {
      if (q.key === "Escape") return hide();
      const to = { ArrowDown: i + 1, ArrowUp: i - 1, Home: 0, End: items.length - 1 }[q.key];
      if (to == null) return;
      q.preventDefault(); items[Math.max(0, Math.min(items.length - 1, to))].focus();
    });
  });
  box.append(...items); plot.prepend(box);
}

function dots(plot, v, label) {
  const pos = (x) => ((x - v.min) / (v.max - v.min)) * 100 + "%", L = pos(v.limit);
  rowList(plot, v.rows.map((r) => ({
    parts: [
      el("div", { class: "line-1" }, el("span", {}, r.name), el("span", { class: "right" }, el("span", {}, r.note), " ", el("b", {}, r.show))),
      el("div", { class: `track g-${r.hand}`, "aria-hidden": "true", style: `--limit:${L}` }, el("span", { class: "zone" }), ...v.ticks.map((t) => el("span", { class: "tick", style: `left:${pos(t)}` })), el("span", { class: "limit" }),
        ...r.others.filter((x) => x <= v.max).map((x) => el("i", { class: "other", style: `left:${pos(x)}` })), r.value > v.max ? el("span", { class: "beyond" }, "\u25b8") : el("i", { style: `left:${pos(r.value)}` })),
    ],
  })), label, (i) => [v.rows[i].name, v.rows[i].more.map(([part, m]) => (part === "margin" ? ["", m, "margin"] : part === "moves" ? ["", m, "movement at the load"] : ["", m, part]))]);
  plot.prepend(el("div", { class: "over", "aria-hidden": "true", style: `--limit:${L}` }, el("span", {}, v.zone), el("span", {}, v.limit_name)));
  plot.append(el("div", { class: "scale", "aria-hidden": "true" }, ...v.ticks.map((t) => el("span", { style: `left:${pos(t)}` }, String(t)))));
}

function bars(plot, v, label) {
  const span = v.max - v.min || 1, pos = (x) => ((x - v.min) / span) * 100, zero = pos(0), named = v.rows.some((r) => r.bars.length > 1) || v.rows.length < 3, both = v.min < 0;
  rowList(plot, v.rows.map((r) => ({
    parts: [el("div", { class: "line-1" }, el("span", {}, r.name)), ...r.bars.map((b) => {
      const p = pos(b.value), bar = b.value && el("i", { class: [b.value < 0 && "less", b.worse && "worse"].filter(Boolean).join(" ") || null, style: `left:${Math.min(p, zero)}%;width:${Math.abs(p - zero)}%` });
      return el("div", { class: `bar g-${b.hand}${named ? "" : " alone"}`, "aria-hidden": "true" }, named ? el("span", {}, short(b.hand)) : null,
        el("div", { class: "track" }, bar || null, both ? el("span", { class: "zero", style: `left:${zero}%` }) : null, b.lo == null ? null : el("span", { class: "range", style: `left:${pos(b.lo)}%;width:${pos(b.hi) - pos(b.lo)}%` })), el("b", {}, b.show));
    })],
  })), label, (i) => [v.rows[i].name, v.rows[i].bars.map((b) => [b.hand, b.show, b.note || short(b.hand)])]);
}

// ---- lines over an axis: drawn new for every width, so the letters keep their size too
function lines(plot, v, label) {
  const names = v.lines.map((l) => short(l.hand)), x1 = Math.max(...v.lines.flatMap((l) => l.points.map((p) => p[0]))), H = 270, L = 40, R = 54, T = 12, B = 30;
  const step = [1, 2, 2.5, 5].flatMap((k) => [k, k * 10, k * 100]).sort((a, b) => a - b).find((k) => v.max / k <= 5) || v.max;
  const last = (l) => l.points.at(-1)[0], text = (x) => v.lines.map((l) => [l.hand, x > last(l) ? "not calculated" : `${at(l.points, x).toFixed(v.digits)} ${v.unit}`, short(l.hand)]); // a line may end before the axis does
  const box = el("div", { class: "lines", tabindex: "0", role: "slider", "aria-label": `${label}. ${v.x}`, "aria-valuemin": 0, "aria-valuemax": x1 }), tip = tipBox(plot);
  plot.prepend(el("p", { class: "axis-name" }, v.y), box);
  let W = 0, X, now = Math.round(x1 / 2 / v.step) * v.step, cross, marks;
  const say = () => { box.setAttribute("aria-valuenow", now); box.setAttribute("aria-valuetext", `${now} ${v.x_unit}: ${text(now).map(([h, q]) => `${long(h)} ${q}`).join(", ")}`); };
  const Y = (q) => H - B - (q / v.max) * (H - T - B);
  const show = (x) => {
    now = Math.max(0, Math.min(x1, Math.round(x / v.step) * v.step)); say();
    [cross, ...marks].forEach((e) => e.setAttribute("visibility", "visible"));
    cross.setAttribute("x1", X(now)); cross.setAttribute("x2", X(now));
    marks.forEach((m, i) => { m.setAttribute("visibility", now > last(v.lines[i]) ? "hidden" : "visible"); m.setAttribute("cx", X(now)); m.setAttribute("cy", Y(at(v.lines[i].points, now))); });
    tip.show(`${now} ${v.x_unit} open`, text(now), (w) => [X(now) > W / 2 ? X(now) - w - 12 : X(now) + 12, box.offsetTop + H - B - 84]);
  };
  const hide = () => { [cross, ...marks].forEach((e) => e.setAttribute("visibility", "hidden")); tip.hide(); };
  function draw() {
    W = box.clientWidth; X = (x) => L + (x / x1) * (W - L - R);
    const svg = document.createElementNS(NS, "svg"); svg.setAttribute("width", W); svg.setAttribute("height", H); svg.setAttribute("aria-hidden", "true"); box.replaceChildren(svg);
    const add = (t, a, s) => { const e = document.createElementNS(NS, t); for (const k in a) e.setAttribute(k, a[k]); if (s != null) e.textContent = s; svg.append(e); return e; };
    if (v.zone) add("rect", { class: "zone", x: L, y: T, width: W - L - R, height: Y(v.limit) - T });
    for (let q = 0; q <= v.max + 1e-9; q += step) { add("line", { x1: L, x2: W - R, y1: Y(q), y2: Y(q), class: q ? "grid" : "axis" }); add("text", { x: L - 8, y: Y(q) + 5, "text-anchor": "end" }, +q.toFixed(2)); }
    for (let x = 0; x <= x1; x += W > 420 ? 20 : 40) add("text", { x: X(x), y: H - B + 20, "text-anchor": "middle" }, x);
    const paths = v.lines.map((l) => { add("path", { class: "line g-" + l.hand, d: l.points.map(([x, q], k) => `${k ? "L" : "M"}${X(x).toFixed(1)} ${Y(q).toFixed(1)}`).join("") }); return l.points; });
    if (v.limit) { // the name of the limit goes where no line runs through it
      add("line", { class: "limit-line", x1: L, x2: W - R, y1: Y(v.limit), y2: Y(v.limit) });
      const t = add("text", { class: "name halo" }, v.limit_name), w = t.getComputedTextLength(), free = (x, y) => { for (let q = x - 4; q <= x + w + 4; q += 3) if (paths.some((p) => { const k = Y(at(p, ((q - L) / (W - L - R)) * x1)); return k > y - 17 && k < y + 8; })) return false; return true; };
      let best = [L + 6, Y(v.limit) - 7];
      search: for (const dy of [-7, 18]) for (let x = L + 6; x <= W - R - w - 6; x += 10) if (free(x, Y(v.limit) + dy)) { best = [x, Y(v.limit) + dy]; break search; }
      t.setAttribute("x", best[0]); t.setAttribute("y", best[1]);
    }
    const ends = v.lines.map((l) => Y(l.points.at(-1)[1])), gap = ends.length > 1 ? 20 - Math.abs(ends[0] - ends[1]) : 0; // the names at the right end never touch
    v.lines.forEach((l, i) => { add("circle", { class: "dot g-" + l.hand, r: 5, cx: X(last(l)), cy: ends[i] }); add("text", { class: "name", x: X(x1) + 11, y: ends[i] + 5 + (gap > 0 ? ((ends[i] > ends[1 - i] ? 1 : -1) * gap) / 2 : 0) }, names[i]); });
    cross = add("line", { class: "cross", y1: T, y2: H - B, visibility: "hidden" });
    marks = v.lines.map((l) => add("circle", { class: "dot g-" + l.hand, r: 5, visibility: "hidden" }));
  }
  const point = (e) => show(((e.clientX - box.getBoundingClientRect().left - L) / (W - L - R)) * x1);
  box.addEventListener("pointermove", point);
  box.addEventListener("pointerdown", (e) => { box.focus({ preventScroll: true }); point(e); });
  box.addEventListener("pointerleave", (e) => { if (e.pointerType === "mouse" && document.activeElement !== box) hide(); });
  box.addEventListener("focus", () => show(now));
  box.addEventListener("blur", hide);
  box.addEventListener("keydown", (e) => {
    if (e.key === "Escape") return hide();
    const to = { ArrowRight: now + v.step, ArrowUp: now + v.step, ArrowLeft: now - v.step, ArrowDown: now - v.step, PageUp: now + 10 * v.step, PageDown: now - 10 * v.step, Home: 0, End: x1 }[e.key];
    if (to != null) { e.preventDefault(); show(to); }
  });
  say();
  new ResizeObserver(() => { if (box.clientWidth && box.clientWidth !== W) { hide0(); draw(); } }).observe(box);
  const hide0 = () => { if (marks) hide(); };
  plot.append(el("p", { class: "axis-name x" }, v.x));
}

// ---- one campaign
const FORM = { dots, bars, lines };
function table(v) {
  const words = new Set(v.table.flatMap((r) => r.map((q, i) => (/^[-+\u2212]?[\d.,]+( |$)/.test(q) ? -1 : i))));
  return el("details", {}, el("summary", {}, "Numbers"), el("div", { class: "scroll" }, el("table", {}, el("thead", {}, el("tr", {}, ...v.head.map((h, i) => el("th", { scope: "col", class: words.has(i) ? null : "num" }, h)))), el("tbody", {}, ...v.table.map((r) => el("tr", {}, ...r.map((q, i) => el(i ? "td" : "th", { scope: i ? null : "row", class: words.has(i) ? null : "num" }, q))))))));
}
const reasons = (c) => { // both hands wait for the same reason: say it once
  const by = new Map(); for (const m of c.missing) by.set(m.why, [...(by.get(m.why) || []), long(m.hand)]);
  return [...by].map(([why, hands]) => [list(hands.filter(Boolean)), why]);
};
function chart(c) {
  const f = el("figure", { class: "chart", id: "result-" + c.key }), body = el("div", {}), say = el("p", { class: "say" });
  const pick = (i) => {
    const v = c.views[i], plot = el("div", { class: "plot" });
    say.textContent = nb(v.text); body.replaceChildren(plot); FORM[v.form](plot, v, v.name ? `${c.question} ${v.name}` : c.question);
    if (v.key) body.append(el("p", { class: "read" }, nb(v.key)));
    body.append(table(v));
    seg?.querySelectorAll("button").forEach((b, k) => b.setAttribute("aria-pressed", k === i));
  };
  const seg = c.views.length > 1 ? el("div", { class: "seg small", role: "group", "aria-label": "What the chart shows" }, ...c.views.map((v, i) => { const b = el("button", { type: "button" }, v.name); b.addEventListener("click", () => pick(i)); return b; })) : null;
  f.append(el("h3", {}, c.question), ...(c.older ? [el("p", { class: "sample" }, "Older parts, not the hand of today")] : []), say, ...(seg ? [seg] : []), body,
    ...reasons(c).map(([h, why]) => el("p", { class: "source" }, el("strong", {}, `${h}: final run still to do.`), " " + why)),
    el("p", { class: "source" }, `Calculated, not measured. Result of ${day(c.date)}. `, record(c, "Full record")));
  pick(0); return f;
}
const waiting = (c) => el("div", { class: "todo" }, el("p", { class: "tag" }, "Final run still to do"), el("h4", {}, c.question), ...reasons(c).map(([h, why]) => el("p", {}, why || `${h} has no result yet.`)),
  c.will.length ? el("p", {}, el("strong", {}, "The final run: "), c.will.join(" ")) : null, el("p", {}, record(c, "The record")));
const group = (g) => el("details", {}, el("summary", {}, `${g.title}: ${g.records.filter((r) => r.final).length} of ${g.records.length} final`),
  el("ul", { class: "files" }, ...g.records.map((r) => el("li", {}, el("a", { href: `${repo(g.page)}#${r.anchor}` }, r.question), el("span", {}, r.answer + (r.final || /still to do|^older parts/.test(r.answer) ? "" : ` (${r.state})`))))));

export function results(d, conf, repoLink) {
  config = conf; repo = repoLink;
  const $ = (s) => document.querySelector(s);
  if (!d) { $("#results-count").textContent = "The charts could not be loaded. All results are also in the files of the project."; return; }
  $("#results-count").textContent = `${d.records} questions have a record: ${d.final} are answered for the parts of today, ${d.records - d.final} still wait for a final run.`;
  $("#charts").append(...d.charts.map(chart));
  if (d.waiting.length) {
    const boxes = el("div", { class: "reasons" }, ...d.waiting.map(waiting)), phone = matchMedia("(max-width:52rem)").matches; // folded on a phone, open on a wide page
    $("#waiting").append(el("h3", {}, "Runs that are not final yet"), el("p", {}, "The parts or the settings have changed since the last run. So we show no number here. Each chart comes to this page after its new run."), phone ? el("details", {}, el("summary", {}, `Show the ${d.waiting.length} questions`), boxes) : boxes);
  }
  $("#records").append(el("h3", {}, "All records"), ...d.groups.map(group));
}
