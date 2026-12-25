// The two line drawings of "How they move". All sizes come from data/mechanisms.json, which tools/stamp.py writes from the CAD (mm).
// Both are seen from the side with the name OLGA and have the same scale. In the CAD x then grows to the left, so the drawings are mirrored.
const D = Math.PI / 180, NS = "http://www.w3.org/2000/svg", VIEW = "-176 -254 352 272";
const FINGER = [[0.6, 0], [0.6, 1], [6.5, 1], [9.2, 0.72], [11.5, 0.6], [30, 0.16], [30, 0]]; // only for the picture: from the pad, share of the finger length

const make = (parent, tag, attrs = {}, text) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (text) e.textContent = text; parent.append(e); return e; };
const front = (list) => list.map(([x, z]) => `${x.toFixed(2)},${(-z).toFixed(2)}`).join(" "); // x, z of the CAD to the picture
const above = (list) => list.map(([x, y]) => `${x.toFixed(2)},${y.toFixed(2)}`).join(" ");    // x, y of the CAD, front edge below
const finger = (x, z, l) => front(FINGER.map(([a, b]) => [x + a, z + b * l]));
const label = (g, x, y, t) => make(g, "text", { x, y }, t);

function gear(parent, r, n) { // simple teeth, only for the picture
  let d = ""; for (let i = 0; i < n; i++) for (const [f, q] of [[-0.25, r - 1.2], [-0.12, r + 1], [0.12, r + 1], [0.25, r - 1.2]]) { const a = ((i + f) / n) * 2 * Math.PI; d += `${d ? "L" : "M"}${(q * Math.cos(a)).toFixed(2)} ${(q * Math.sin(a)).toFixed(2)}`; }
  const g = make(parent, "g"); make(g, "path", { d: d + "Z", class: "drive" }); make(g, "circle", { r: 3, class: "pin" }); make(g, "path", { d: `M0 3V${r - 2.5}`, class: "thin" }); return g;
}
function belt(e, a, b, r) { // a bar with round ends from a to b
  const l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = [(-(b[1] - a[1]) / l) * r, ((b[0] - a[0]) / l) * r], P = ([x, z], s) => `${(x + s * n[0]).toFixed(2)} ${(-(z + s * n[1])).toFixed(2)}`;
  e.setAttribute("d", `M${P(a, 1)}L${P(b, 1)}A${r} ${r} 0 0 1 ${P(b, -1)}L${P(a, -1)}A${r} ${r} 0 0 1 ${P(a, 1)}Z`);
}
const put = (e, [x, z]) => { e.setAttribute("cx", x.toFixed(2)); e.setAttribute("cy", (-z).toFixed(2)); };

// ---- OLGA Link. u: 0 closed, 1 parked fully open. The motor turns evenly
export function linkPose(m, u) { // angle of the cam, opening, and the points of one side
  const k = u * (m.turn.length - 1), i = Math.min(m.turn.length - 2, Math.floor(k)), at = (c) => m.turn[i][c] + (k - i) * (m.turn[i + 1][c] - m.turn[i][c]), deg = at(0), open = at(1);
  const th = Math.asin((open / 2 + m.pad - m.a[0]) / m.arm), v = [Math.sin(th), Math.cos(th)], w = [v[1], -v[0]], q = th - m.lever[1] * D, a = m.a, b = [a[0] + m.off[0], a[1] + m.off[1]];
  const on = (o, [lat, s]) => [o[0] + lat * w[0] + s * v[0], o[1] + lat * w[1] + s * v[1]];
  return { deg, open, a, b, c: on(a, [0, m.arm]), d: on(b, [0, m.arm]), roller: [a[0] - m.lever[0] * Math.sin(q), a[1] - m.lever[0] * Math.cos(q)], spring: [on(b, m.spring[1]), on(a, m.spring[0])] };
}
function drawLink(svg, m) {
  svg.setAttribute("viewBox", VIEW); label(svg, -172, 11, "Front, cover off");
  const g = make(svg, "g", { transform: "scale(-1 1)" });
  make(g, "polygon", { points: front(m.body), class: "body" });
  const spot = make(g, "g", { transform: `translate(0 ${-m.axis})` }), disc = make(spot, "g");
  make(disc, "circle", { r: m.disc, class: "drive" });
  for (const line of m.grooves) for (const [cls, w] of [["groove", m.groove], ["groove in", m.groove - 2.4]]) make(disc, "polyline", { points: front(line), class: cls, "stroke-width": w });
  make(disc, "circle", { r: 3, class: "pin" });
  const side = [1, -1].map((s) => {
    const k = make(g, "g", { transform: `scale(${s} 1)` }), p = {};
    p.outer = make(k, "path", { class: "move" }); p.spring = make(k, "polyline", { class: "thin" }); p.knuckle = make(k, "polygon", { class: "move" }); p.inner = make(k, "path", { class: "move" }); p.finger = make(k, "polygon", { class: "move" });
    p.lever = make(k, "path", { class: "drive" }); p.roller = make(k, "circle", { r: m.roller - 0.6, class: "drive" }); p.dots = [0, 1, 2, 3].map(() => make(k, "circle", { r: 3, class: "pin" }));
    return p;
  });
  return (u) => {
    const p = linkPose(m, u), x = p.open / 2, z = p.c[1] + m.seat, [s0, s1] = p.spring, l = Math.hypot(s1[0] - s0[0], s1[1] - s0[1]), n = [(s1[1] - s0[1]) / l, -(s1[0] - s0[0]) / l];
    disc.setAttribute("transform", `rotate(${p.deg.toFixed(2)})`);
    const zigzag = Array.from({ length: 19 }, (_, i) => { const f = i / 18, w = i % 18 ? (i % 2 ? 4.5 : -4.5) : 0; return [s0[0] + f * (s1[0] - s0[0]) + w * n[0], s0[1] + f * (s1[1] - s0[1]) + w * n[1]]; });
    for (const q of side) {
      belt(q.outer, p.b, p.d, m.eye - 1.5); belt(q.inner, p.a, p.c, m.eye - 1.5); belt(q.lever, p.a, p.roller, m.eye - 1.5); q.spring.setAttribute("points", front(zigzag)); put(q.roller, p.roller);
      q.knuckle.setAttribute("points", front([[x + 2, z], [x + 34, z], [p.d[0] + 7, p.d[1]], [p.d[0], p.d[1] - 8], [p.c[0], p.c[1] - 8], [x + 2, p.c[1] - 2]])); q.finger.setAttribute("points", finger(x, z, m.tip));
      [p.a, p.b, p.c, p.d].forEach((v, i) => put(q.dots[i], v));
    }
  };
}

// ---- OLGA Rail: above the hand from the front, below the drive from the fingertips. The rear half is the front half turned by half a turn
function drawRail(svg, m) {
  svg.setAttribute("viewBox", VIEW); label(svg, -172, -80, "Front"); label(svg, -172, -20, "From above,"); label(svg, -172, -7, "cover off");
  const a = make(svg, "g", { transform: "translate(0 -76) scale(-1 1)" }), b = make(svg, "g", { transform: "translate(0 -24) scale(-1 1)" }), [w, h] = m.half, [mid, len, line, back] = m.rack, [bx, b0, b1] = m.block;
  const fingers = [1, -1].map((s) => { const k = make(make(a, "g", { transform: `scale(${s} 1)` }), "g"); make(k, "polygon", { points: finger(0, m.seat, m.tip), class: "move" }); return k; });
  make(a, "polygon", { points: front(m.body), class: "body solid" });
  make(b, "rect", { x: -w, y: -h, width: 2 * w, height: 2 * h, rx: 8, class: "body" });
  const n = Math.round(2 * m.gear), pitch = (2 * Math.PI * m.gear) / n, count = Math.floor(len / pitch), teeth = [];
  for (let i = 0; i < count; i++) { const x = mid - (count / 2 - i) * pitch; teeth.push([x + 0.1 * pitch, line + 1.2], [x + 0.35 * pitch, line - 1], [x + 0.65 * pitch, line - 1], [x + 0.9 * pitch, line + 1.2]); } // points to the gear
  const half = [1, -1].map((s) => {
    const k = make(b, "g", { transform: `scale(${s} ${s})` }); make(k, "rect", { x: -m.rail[0] / 2, y: m.rail[1], width: m.rail[0], height: m.rail[2] - m.rail[1], class: "body" });
    const j = make(k, "g"); for (const x of bx) make(j, "rect", { x: x - 14.5, y: b0, width: 29, height: b1 - b0, rx: 1, class: "move" });
    make(j, "polygon", { points: above([[mid - len / 2, back], [mid - len / 2, line + 1.2], ...teeth, [mid + len / 2, line + 1.2], [mid + len / 2, back]]), class: "drive" }); return j;
  });
  const p = gear(b, m.gear, n);
  const jaws = [1, -1].map((s) => { const j = make(make(b, "g", { transform: `scale(${s} ${s})` }), "g"); make(j, "polygon", { points: above(m.jaw), class: "ghost" }); return j; });
  return (u) => {
    const deg = u * m.end, x = (deg * D * m.gear).toFixed(2); for (const e of [...fingers, ...half, ...jaws]) e.setAttribute("transform", `translate(${x} 0)`);
    p.setAttribute("transform", `rotate(${(180 / n - deg).toFixed(2)})`);
  };
}

export async function start() {
  const data = await fetch(new URL("data/mechanisms.json", import.meta.url)).then((r) => { if (!r.ok) throw new Error(`mechanisms.json: ${r.status}`); return r.json(); });
  const list = [...document.querySelectorAll("svg[data-mech]")].map((svg) => (svg.dataset.mech === "rail" ? drawRail : drawLink)(svg, data[svg.dataset.mech]));
  const btn = document.getElementById("mech-play"), calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let on = !calm, seen = false, t = 0.25, last = 0, busy = false;
  const draw = () => { const u = 0.5 - 0.5 * Math.cos(2 * Math.PI * t); list.forEach((f) => f(u)); };
  const tick = (now) => { if (!on || !seen || document.hidden) { busy = false; return; } t += Math.min(50, now - last) / 7000; last = now; draw(); requestAnimationFrame(tick); };
  const wake = () => { if (on && seen && !busy && !document.hidden) { busy = true; last = performance.now(); requestAnimationFrame(tick); } };
  const text = () => { btn.textContent = on ? "Stop the drawings" : "Move the drawings"; };
  btn.addEventListener("click", () => { on = !on; text(); wake(); });
  new IntersectionObserver((e) => { seen = e.at(-1).isIntersecting; wake(); }).observe(document.querySelector(".mech"));
  document.addEventListener("visibilitychange", wake);
  text(); draw();
  return { draw: (u) => { on = false; text(); list.forEach((f) => f(u)); } }; // for tests
}
