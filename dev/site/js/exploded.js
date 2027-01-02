// The exploded view of a whole hand: every real part, slowly taken apart and put together again.
//
//   import { mountExploded } from "./js/exploded.js";
//   const view = await mountExploded(document.querySelector("#parts"), { hand: "link" });     // or "rail", "iris"
//
// It fills the element itself (switch, stage, slider, card, list of parts). Style: css/three.css.
// Data: data/<hand>.json and models/<hand>.glb from dev/site/tools/export_site_data.py. three.js is loaded only when the view comes near the screen.
// CAD axes: x along the way of the fingers, y to the front, z up, all in mm.
import { HANDS, at, clamp, el, grams, how, links, load, mix, model as loadModel, plain, pose, price, style, three, tint } from "./model3d.js";

const MADE = [["printed", "3D printed"], ["machined", "Machined by a shop"], ["bought", "Bought"]];
const VIEW = { link: [30, 21], rail: [31, 21], iris: [68, 24] }, PHONE = { link: [39, 25], rail: [42, 23], iris: [68, 26] };       // first look: degrees round the hand (0 is the right side, 90 the front) and above the ground
const OPEN = 70;                                           // mm between the fingers in the exploded view

// Where the parts go. First fitting line counts: [part@group, to, from].
// to: shift in mm when fully exploded. from: shift of the place it sits in, the thin line starts there. x, y are signs of the side the part is on.
// u, v is the way out from the middle of the hand, length 1: OLGA Iris has the same parts three times round its middle. z is the height of the part in the hand.
const PLACE = {
  link: (x, y) => {
    const door = [0, -322, 0], back = [0, -226, 0], front = [0, 296, 0], motor = [0, -96, 0], plate = [0, -14, 0], cam = [0, 58, 0], lever = [0, 130, 0], foot = [0, 0, -128];
    const inner = [x * 48, 0, 118], outer = [x * 190, 0, 118], spring = [x * 118, 0, 118], knee = [x * 14, 0, 176], tip = [x * 14, 0, 214];
    const add = (a, ...b) => a.map((v, i) => v + b[i]);
    return [
      ["Rear Door", door], ["Back Shell", back], ["Front Shell", front], ["Rim Guard", [0, 196, 0]],
      ["b688*", y < 0 ? add(back, 0, 58, 0) : add(front, 0, -52, 0), y < 0 ? back : front],
      ["insert_m3#8", add(front, 0, -40, 0), front], ["insert_m3#1", add(back, 0, 46, 0), back], ["insert_m3#11", add(back, x * 16, 0, 0), back], ["m3x8_csk#11", add(back, x * 34, 0, 0), back],
      ["m3x50_csk", add(back, 0, -62, 0), back], ["m3x8_csk#3", add(plate, 0, 26, 0), plate], ["m2.5x8_csk@body", add(plate, 0, 26, 0), plate], ["Motor Plate", plate],
      ["ak45_10", motor], ["plug_link", add(motor, 0, -42, -14), motor], ["olga_cable_tie#3", add(motor, 26, -20, -20), motor],
      ["olga_robot_cable", add(back, -46, -20, -34), add(back, -46, -20, -34)], ["Cable Grommet", add(back, -34, -11, 0), back], ["olga_cable_tie#2", add(back, -20, -5, 0), back],
      ["Board", [0, 0, -52]], ["USB Flap", [66, 0, -52], [0, 0, -52]], ["Foot Strip", [x * 46, 0, -86], foot], ["m4x10_csk#15", [x * 74, 0, -86], foot],
      ["Robot Plate", foot], ["Centring Ring", add(foot, 0, 0, -34), foot], ["m6x10_low", add(foot, 0, 0, 32), foot], ["dowel_6x12", add(foot, 0, 0, -34), foot],
      ["Cam Disc", cam], ["Stop Strip", add(cam, 0, 16, 0), cam], ["m2.5x8_csk@cam", add(cam, 0, 30, 0), cam],
      ["Lever Plate*", lever], ["b695zz", add(lever, 0, -18, 0), lever], ["shim_5x7x0.5@in*", add(lever, 0, -10, 0), lever], ["dowel_5x10", add(lever, 0, 20, 0), lever], ["dowel_8x12", add(lever, 0, 20, 0), lever],
      ["Lever Cover*", add(lever, 0, 32, 0), lever], ["m2.5x5_csk", add(lever, 0, 50, 0), lever], ["m4x10_csk#7", add(lever, 0, 24, 0), lever],
      ["Inner Arm*", inner], ["standoff*", add(inner, 0, 34, 0), inner], ["*@in*", add(inner, 0, y * 32, 0), inner],
      ["Outer Arm*", outer], ["*@out*", add(outer, 0, y * 32, 0), outer],
      ["Spring Post", add(spring, 0, 0, 34), spring], ["Spring Tube", add(spring, 0, 0, -34), spring], ["spring_*", spring],
      ["Knuckle Seat", knee], ["dowel_5x36", add(knee, 0, -40, 0), knee], ["shim*", add(knee, 0, y * 20, 0), knee], ["*nut*", add(knee, 0, 24, 0), knee],
      ["Hard Finger*", tip], ["TPU Pad*", add(tip, x * -22, 0, 0), tip], ["m5*", add(tip, 0, 0, 46), tip], ["*", [0, 0, 0]],
    ];
  },
  rail: (x, y) => {
    const back = [0, -176, 0], front = [0, 176, 0], shell = y < 0 ? back : front, foot = [0, 0, -164], board = [0, 0, -98], motor = [0, 0, -52], plate = [0, 0, -12], hub = [0, 0, 22], gear = [0, 0, 52];
    const jaw = [0, y * 64, 122], rack = [0, y * 64, 98], block = [0, y * 100, 122], rail = [0, y * 146, 122], deck = [0, 0, 214], tip = [x * 18, 0, 242];
    const add = (a, ...b) => a.map((v, i) => v + b[i]);
    return [
      ["Front Shell", front], ["Back Shell", back], ["insert_m3@body", add(shell, 0, y * -26, 0), shell], ["dowel_3x12", add(front, 0, -44, 0), front], ["m3x40_csk", add(back, 0, -52, 0), back],
      ["nut_m3", add(plate, 0, 0, 26), plate], ["m3_washer", add(plate, 0, 0, -16), plate], ["m3x12_cap@body", add(plate, 0, 0, -28), plate], ["Motor Plate", plate], ["m2.5x8_csk@body", add(plate, 0, 0, 18), plate],
      ["ak45_10", motor], ["plug_rail", add(motor, 0, 34, -8), motor],
      ["Board", board], ["m2x6*", add(board, 0, 0, -26), board], ["USB Flap", add(board, 42, 0, 0), board], ["Foot Strip", [x * 46, 0, -132], foot], ["m4x10_csk", [x * 74, 0, -132], foot],
      ["Robot Plate", foot], ["Centring Ring", add(foot, 0, 0, -30), foot], ["m6x10_low", add(foot, 0, 0, 28), foot], ["dowel_6x12", add(foot, 0, 0, -30), foot],
      ["olga_robot_cable", add(back, -40, -34, -20), add(back, -40, -34, -20)], ["Cable Grommet", add(back, -30, -18, 0), back], ["tie_*", add(back, -16, -10, 0), back],
      ["Hub", hub], ["m2.5x8_csk@pinion", add(hub, 0, 0, 14), hub], ["pinion*", gear],
      ["Jaw", jaw], ["rack*", rack], ["m3x12_cap", add(rack, 0, 0, -16), rack], ["Nose", add(jaw, x * 34, 0, 0), jaw], ["m3x12_csk#3", add(jaw, x * 34, y * 18, 0), jaw], ["insert_m3#1", add(jaw, x * 34, y * 10, 0), jaw],
      ["Spring Plug", [x * 46, 0, 176]], ["m3x12_csk", [x * 62, 0, 176]], ["m3x20_csk", [x * 66, 0, 176]], ["spring_k44", [0, y * 12, 176]], ["spring_k17", [0, y * 30, 176]],
      ["m3x8_csk", add(jaw, 0, y * 16, 0), jaw], ["shim*", add(block, 0, y * -8, 0), block], ["mgn9c", block], ["mgn9_rail*", rail], ["m3x6_cap", add(rail, 0, y * -16, 0), rail],
      ["Stop*", add(shell, x * 24, 0, 0), shell], ["Deck", deck],
      ["Hard Finger*", tip], ["TPU Pad*", add(tip, x * -22, 0, 0), tip], ["m5*", add(tip, 0, 0, 46), tip], ["*", [0, 0, 0]],
    ];
  },
  iris: (x, y, u, v, z) => { // body and crown stay in the middle, motor and foot go down, every arm with its sector, spring and bearings goes outward
    const foot = [0, 0, -216], board = [0, 0, -184], motor = [0, 0, -150], plate = [0, 0, -136], hub = [0, 0, -118], gear = [0, 0, -100], crown = [0, 0, 96];
    const add = (a, ...b) => a.map((q, i) => q + b[i]), out = (r, h) => [r * u, r * v, h], up = (h) => out(118, h);
    return [
      ["Body", [0, 0, 0]], ["insert_m3", [0, 0, 20]], ["insert_m4_long", [0, 0, 24]], ["Crown", crown], ["m4x35_csk", add(crown, 0, 0, 40), crown], ["Stop Pad", add(out(26, 0), 0, 0, 96), crown],
      ["Motor Plate", plate], ["m2.5x8_csk@body", add(plate, 0, 0, 12), plate], ["m3x6_cap", add(plate, 0, 0, -14), plate], ["ak45_10", motor], ["plug_iris", out(34, -150), motor],
      ["Hub", hub], ["m2.5x8_csk@pinion", add(hub, 0, 0, -10), hub], ["pinion*", gear],
      ["Board", board], ["m2x6*", add(board, 0, 0, -18), board], ["USB Flap", [x * 46, 0, 0]], ["Foot Strip", [x * 42, 0, 0]], ["m4x10_csk", [x * 68, 0, 0]],
      ["Robot Plate", foot], ["Centring Ring", add(foot, 0, 0, -24), foot], ["m6x10_low", add(foot, 0, 0, 24), foot], ["dowel_6x12", add(foot, 0, 0, -24), foot],
      ["olga_robot_cable", out(70, -60), out(70, -60)], ["Cable Grommet", out(46, 0)], ["olga_cable_tie", out(58, 0)],
      ["m6x12_csk#5", up(-76), up(0)], ["wave_washer_24", up(-52), up(0)], ["b6802", up(-38), up(0)], ["spring_*", up(-6), up(0)], ["Sector", up(46)], ["standoff*#5", up(72), up(46)], ["b6805", up(78), up(46)],
      ["Arm", up(104)], ["m6x12_csk#6", up(z > 113 ? 130 : 84), up(104)], ["standoff*", up(128), up(104)], ["Finger Sleeve", up(176), up(104)], ["*", [0, 0, 0]],
    ];
  },
};
// everything on one pivot of OLGA Iris goes out the same way, so that it stays in one line. The pivots stand at 90, 210 and 330 degrees
function outward(hand, group, c) {
  const way = Math.atan2(c[1], c[0]), axis = (n) => (Math.PI / 6) * (4 * n - 1), near = axis(Math.round(((way * 6) / Math.PI + 1) / 4)), arm = /^arm(\d)$/.exec(group);
  return arm ? axis(arm[1]) : hand === "iris" && Math.abs(way - near) < 0.18 ? near : way;
}

// names that stay visible: [part, or part#3 for the third one in the model, side, text, place of the text from the part in px at full size, not on a phone, place on a phone]
const NAMES = {
  link: [["Hard Finger 62", -1, "Finger with soft pad", 96, -34, 0, [0, -92]], ["Knuckle Seat", 1, "Knuckle", -110, 6, 1], ["Outer Arm Left", 0, "Outer arm", 92, 20, 0, [10, -124]], ["spring_9657k517", 1, "Closing spring", -120, -52, 0, [-20, -110]], ["ak45_10", 0, "Motor with gearbox", -40, 104],
    ["Cam Disc", 0, "Cam disc", 10, 96], ["Lever Plate Right", 0, "Lever with roller", 62, -118, 1], ["Front Shell", 0, "Front shell", 40, -104, 0, [-90, 110]], ["Back Shell", 0, "Back shell", -84, -96, 1], ["Board", 0, "Controller board", -84, 46], ["Robot Plate", 0, "Robot plate", 122, 22, 0, [-90, 52]]],
  rail: [["Hard Finger 62", -1, "Finger with soft pad", 96, -30, 0, [0, -92]], ["Deck", 0, "Deck", -110, -34, 1], ["mgn9_rail_150", 1, "Steel rail", 104, -34, 0, [30, -96]], ["Jaw", 1, "Jaw", 144, 26, 1], ["pinion_m1_24_b12", 0, "Gear", 96, 8], ["ak45_10", 0, "Motor with gearbox", -76, 34],
    ["Front Shell", 0, "Front shell", 66, -96, 0, [0, 120]], ["Back Shell", 0, "Back shell", -84, -96, 1], ["Board", 0, "Controller board", -128, 34], ["Robot Plate", 0, "Robot plate", 116, 22]],
  iris: [["Finger Sleeve#3", 0, "Soft finger", -70, -60, 0, [-20, -50]], ["Arm#3", 0, "Arm", -70, -20, 0, [-10, -60]], ["b6805#3", 0, "Ball bearing", -70, -6, 1], ["Sector#3", 0, "Sector", -70, 14, 0, [-32, 10]], ["spring_low#3", 0, "Closing spring", -70, 16, 1], ["Crown", 0, "Crown", -62, -66, 1],
    ["Body", 0, "Body", -100, 2, 1], ["pinion_m15_18_b12", 0, "Gear", -84, 34], ["ak45_10", 0, "Motor with gearbox", 84, 14, 0, [-26, 4]], ["Board", 0, "Controller board", -96, 10, 1], ["Robot Plate", 0, "Robot plate", 90, 14, 0, [-50, 30]]],
};
const LOOP = [["shut", 1300], ["grip", 2600], ["shut", 500], ["apart", 4200], ["held", 7000], ["together", 3400]];       // ms

const ease = (t) => t * t * t * (t * (6 * t - 15) + 10);
const like = (pat) => new RegExp("^" + pat.split("*").map((s) => s.replace(/[.+?^${}()|[\]\\]/g, "\\$&")).join(".*") + "$");

export async function mountExploded(host, { hand = "link", build = "build.html" } = {}) {
  if (typeof host === "string") host = document.querySelector(host);
  style();
  const S = { hand: HANDS.includes(hand) ? hand : "link", k: 0, open: OPEN, hot: null, pin: null, touched: false, play: true, az: 0, el: 0, zoom: 1 };
  const calm = matchMedia("(prefers-reduced-motion: reduce)"), conf = await load("data/config.json").catch(() => ({ link: { name: "OLGA Link" }, rail: { name: "OLGA Rail" }, iris: { name: "OLGA Iris" }, repo: "", branch: "main" }));
  let D, T3 = null;                                         // data of the hand, the 3D scene
  if (calm.matches) { S.play = false; S.k = 1; }

  // ---- the page around it
  const b = (text, on, a = {}) => el("button", { type: "button", class: "small", ...a, onclick: on }, text);
  const pick = Object.fromEntries(HANDS.map((h) => [h, b(conf[h].name, () => show(h), { class: null })]));
  const still = el("img", { alt: "", hidden: true }), wait = el("div", { class: "wait", role: "status" }, "Loading the 3D model"), names = el("div", { class: "x3d-names", "aria-hidden": "true" }), card = el("div", { class: "x3d-card", hidden: true });
  const NSV = "http://www.w3.org/2000/svg", lines = document.createElementNS(NSV, "svg"); lines.setAttribute("class", "x3d-lines"); lines.setAttribute("aria-hidden", "true");
  const stage = el("div", { class: "stage" }, still, lines, names, wait), playB = b("Pause", () => { S.touched = true; S.play ? stop() : start(); }), slider = el("input", { type: "range", min: 0, max: 100, value: S.k * 100, step: 1, "aria-label": "From assembled to exploded" });
  const go = el("a"), list = el("div", { class: "x3d-list" }), sum = el("summary");
  const tools = el("div", { class: "x3d-tools" }, el("label", {}, el("span", {}, "Assembled"), slider, el("span", {}, "Exploded")), playB, b("Reset view", home), go);
  host.classList.add("x3d"); host.replaceChildren(el("div", { class: "tab-list", role: "group", "aria-label": "Which hand" }, ...Object.values(pick)), el("div", { class: "x3d-wrap" }, stage, card), tools, el("details", {}, sum, list));
  slider.addEventListener("input", () => { stop(); S.k = slider.value / 100; S.open = OPEN; T3?.wake(); });

  // ---- card and list
  const same = (i) => D.parts.map((p, k) => [p, k]).filter(([p]) => p.sig === D.parts[i].sig).map(([, k]) => k);       // left and right are one kind
  function fill(i) {
    const p = D.parts[i], n = same(i).reduce((s, k) => s + D.parts[k].n, 0), cost = price(p, n), to = links(conf, p);
    card.replaceChildren(S.pin === i ? b("\u00d7", () => choose(null), { class: "small x3d-close", "aria-label": "Close" }) : "", el("strong", {}, plain(p)), el("p", {}, p.does),
      el("p", {}, `${n === 1 ? "One" : n} in the hand. ${how(p)}, ${grams(p)}${n > 1 ? " each" : ""}.${cost ? " " + cost + "." : ""}`), to.length ? el("p", { class: "x3d-links" }, ...to) : "");
  }
  function mark() { // S.pin: clicked or chosen in the list, S.hot: under the mouse
    const i = S.hot ?? S.pin; card.hidden = i == null; if (i != null) fill(i);
    const on = i == null ? null : new Set(same(i)); list.querySelectorAll("button").forEach((q) => q.setAttribute("aria-pressed", String(on?.has(+q.dataset.i) || false)));
    names.classList.toggle("is-dim", i != null); lines.classList.toggle("is-dim", i != null); T3?.light(on);
  }
  const hover = (i) => { if (i !== S.hot) { S.hot = i; mark(); } };
  const choose = (i) => { S.pin = i; S.hot = null; if (i != null) { stop(); if (S.k < 0.5) T3?.to(1); } mark(); };
  host.addEventListener("keydown", (e) => { if (e.key === "Escape" && S.pin != null) choose(null); });
  function partList() {
    const seen = new Set(), kinds = D.parts.map((p, i) => [p, i]).filter(([p]) => !seen.has(p.sig) && seen.add(p.sig));
    sum.textContent = `All parts of ${conf[S.hand].name}`;
    list.replaceChildren(...MADE.map(([m, t]) => el("div", {}, el("h3", {}, t), el("ul", {}, ...kinds.filter(([p]) => p.made === m).sort((a, c) => plain(a[0]).localeCompare(plain(c[0]), "en", { numeric: true })).map(([p, i]) => {
      const q = b("", () => { choose(S.pin === i ? null : i); if (S.pin != null) stage.scrollIntoView({ block: "nearest", behavior: calm.matches ? "auto" : "smooth" }); }, { "data-i": i, "aria-pressed": "false" });
      q.append(el("span", {}, plain(p)), el("small", {}, `${same(i).reduce((s, k) => s + D.parts[k].n, 0)}\u00a0\u00d7`));
      q.addEventListener("pointerenter", (e) => { if (e.pointerType === "mouse") hover(i); }); q.addEventListener("pointerleave", () => hover(null));
      return el("li", {}, q);
    })))));
  }

  // ---- the loop: closed, a short grip, apart, held, together
  let t0 = 0, held = false;
  function start() { S.play = true; playB.textContent = "Pause"; t0 = 0; S.from = S.k > 0.5 ? 4 : 0; if (S.pin != null) { S.pin = null; mark(); } T3?.wake(); }
  function stop() { S.play = false; S.touched = true; playB.textContent = "Play"; }
  function beat(now, dt) {
    if (S.hot != null) return true;                          // the hand waits while someone looks at a part
    if (!t0) { t0 = 1; S.at = LOOP.slice(0, S.from || 0).reduce((s, q) => s + q[1], 0); } else S.at += Math.min(dt, 60);
    let t = S.at % LOOP.reduce((s, q) => s + q[1], 0), i = 0; while (t > LOOP[i][1]) t -= LOOP[i++][1];
    const f = t / LOOP[i][1], what = LOOP[i][0];
    S.k = what === "apart" ? f : what === "held" ? 1 : what === "together" ? 1 - f : 0; S.open = what === "grip" ? OPEN * (0.5 + 0.5 * Math.cos(2 * Math.PI * ease(f))) : OPEN; slider.value = S.k * 100; return true;
  }
  function home() { S.pin = S.hot = null; mark(); T3?.home(); }

  const first = () => (stage.clientWidth && stage.clientWidth < 640 ? PHONE : VIEW)[S.hand], stillShow = () => { still.src = at(`img/exploded_${S.hand}.webp`); };

  async function show(h) {
    S.hand = h; S.pin = S.hot = null; for (const k of HANDS) pick[k].setAttribute("aria-pressed", String(k === h)); host.dataset.hand = h;
    go.href = `${build}?hand=${h}`; go.textContent = "Build this hand"; [S.az, S.el] = first(); S.zoom = 1;
    if (still.src) stillShow(); still.alt = `${conf[h].name} taken apart: every part of the hand along its axes`;
    D = await load(`data/${h}.json`); if (S.hand !== h) return; partList(); mark(); if (S.play) { t0 = 0; S.from = 0; S.k = 0; } await T3?.show();
  }
  const api = { state: S, show, choose, hover, stop, start, set(o) { stop(); Object.assign(S, o); slider.value = S.k * 100; T3?.wake(); }, ready: null };
  await show(S.hand);
  if (S.play === false) playB.textContent = "Play";
  api.ready = new Promise((ok) => {
    const near = new IntersectionObserver(async (e) => {
      if (!e.some((q) => q.isIntersecting)) return; near.disconnect();
      try { T3 = await scene(await three()); await T3.show(); wait.hidden = true; host.classList.add("is-live"); }
      catch (err) { console.warn("3D view off:", err.message); T3 = null; stillShow(); still.hidden = false; wait.hidden = true; tools.hidden = true; host.classList.add("is-still"); }
      ok(api);
    }, { rootMargin: "700px" }); near.observe(stage);
  });
  host.exploded = api; return api;

  // ---- the scene
  async function scene(T) {
    const gl = new T.WebGLRenderer({ antialias: true, alpha: true, powerPreference: "high-performance" }), cv = gl.domElement, V = (...a) => new T.Vector3(...a);
    gl.setPixelRatio(Math.min(devicePixelRatio, 2)); gl.toneMapping = T.ACESFilmicToneMapping;
    const sc = new T.Scene(), cam = new T.OrthographicCamera(-1, 1, 1, -1, 1, 6000); sc.environment = new T.PMREMGenerator(gl).fromScene(new T.RoomEnvironment(), 0.03).texture;
    const key = new T.DirectionalLight("#ffffff", 2.4), rim = new T.DirectionalLight("#dfe9ff", 1.6); sc.add(key, key.target, rim, rim.target);
    cv.tabIndex = 0; cv.setAttribute("role", "application"); cv.setAttribute("aria-label", "3D view of all parts. Arrow keys turn it, plus and minus zoom, R resets the view. The list below the picture names every part."); stage.prepend(cv);
    const models = {}, ghosts = new Map(), hot = new T.MeshStandardMaterial({ roughness: 0.42, metalness: 0.05 });
    const css = (n) => getComputedStyle(host).getPropertyValue(n).trim();
    let M = null, asked = false, near = true, last = 0, glide = null, W = 1, H = 1, spin = [0, 0];

    function looks() {
      gl.toneMappingExposure = 1.05; sc.environmentIntensity = 0.85;
      hot.color.set(css("--hand-link")); hot.emissive.copy(hot.color).multiplyScalar(0.12);
      for (const m of Object.values(models)) { tint(m); m.trail.material.color.set(css("--line")); }
      for (const [mat, g] of ghosts) g.color.copy(mat.color);
      wake();
    }
    const ghost = (m) => { if (!ghosts.has(m)) { const g = m.clone(); g.transparent = true; g.opacity = 0.13; g.depthWrite = false; ghosts.set(m, g); } return ghosts.get(m); };
    async function model(h) {
      if (models[h]) return models[h];
      const m = await loadModel(T, h), d = m.d, top = m.top;
      sc.add(top); pose(m, OPEN); top.updateMatrixWorld(true);
      const box = new T.Box3(), N = Math.max(...d.items.map((q) => q[2]));
      for (const p of m.items) { // size of the part and its place in the exploded view
        box.setFromObject(p.o); p.mid = box.getCenter(V()); p.size = box.getSize(V()); const c = [p.mid.x, -p.mid.z, p.mid.y], id = d.parts[p.part].id, sx = Math.sign(Math.round(c[0])) || 1, sy = Math.sign(Math.round(c[1])) || 1;
        const way = outward(h, p.group, c), line = PLACE[h](sx, sy, Math.cos(way), Math.sin(way), c[2]).find(([q]) => matches(q, id, p.group, p.step));
        p.side = sx; p.to = V(...line[1]); p.seat = V(...(line[2] || [0, 0, 0])); p.late = ((N - (h === "link" && /^spr/.test(p.group) ? 5 : p.step)) / (N - 1)) * 0.5;       // the springs of OLGA Link leave with the arms
      }
      const g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(new Float32Array(m.items.length * 12), 3)); m.trail = new T.LineSegments(g, new T.LineBasicMaterial({ transparent: true })); m.trail.frustumCulled = false; sc.add(m.trail);
      return (models[h] = m);
    }
    const rule = new Map(), matches = (q, id, group, step) => { if (!rule.has(q)) { const [head, s] = q.split("#"), [n, g] = head.split("@"); rule.set(q, [like(n), g && like(g), s && +s]); } const [n, g, s] = rule.get(q); return n.test(id) && (!g || g.test(group)) && (!s || s === step); };
    const inv = new T.Quaternion(), tmp = V(), tmp2 = V();
    const along = (v, u, out) => { const up = Math.abs(v.z) > 1, c = ease(clamp(up ? (u - 0.3) / 0.7 : u)); return out.set(v.x * c, v.y * c, v.z * ease(clamp(u / 0.7))); }; // first up, then to the side
    function place(m, k) { // last part on, first part off
      const L = m.trail.geometry.attributes.position; let n = 0;
      for (const p of m.items) {
        const u = clamp((k - p.late) / 0.5); along(p.to, u, tmp); p.now = (p.now || V()).set(p.mid.x + tmp.x, p.mid.y + tmp.z, p.mid.z - tmp.y);
        along(p.seat, u, tmp2); const s = [p.mid.x + tmp2.x, p.mid.y + tmp2.z, p.mid.z - tmp2.y], corner = Math.abs(p.to.z - p.seat.z) > 1 && Math.hypot(p.to.x - p.seat.x, p.to.y - p.seat.y) > 1;
        L.setXYZ(n++, ...s); if (corner) { L.setXYZ(n++, s[0], p.now.y, s[2]); L.setXYZ(n++, s[0], p.now.y, s[2]); } L.setXYZ(n++, p.now.x, p.now.y, p.now.z);
        tmp.applyQuaternion(inv.copy(p.o.parent.quaternion).invert()).divide(p.o.parent.scale); p.o.position.copy(p.home).add(tmp);
      }
      m.trail.geometry.setDrawRange(0, n); L.needsUpdate = true; m.trail.material.opacity = (api.lit ? 0.18 : 0.75) * clamp(k * 2.5); m.trail.visible = k > 0.02;
    }

    // ---- camera: always fits the hand, from the size when assembled to the size when exploded
    const dir = V(), side = V(), up = V();
    function axes() { const a = (S.az * Math.PI) / 180, e = (S.el * Math.PI) / 180; dir.set(Math.cos(e) * Math.cos(a), Math.sin(e), -Math.cos(e) * Math.sin(a)); side.set(0, 1, 0).cross(dir).normalize(); up.copy(dir).cross(side); }
    function extent(m) { const r = [1e9, -1e9, 1e9, -1e9]; for (const p of m.items) { const c = p.now, q = p.size, hx = (Math.abs(side.x) * q.x + Math.abs(side.z) * q.z) / 2, hy = (Math.abs(up.x) * q.x + Math.abs(up.y) * q.y + Math.abs(up.z) * q.z) / 2, X = c.dot(side), Y = c.dot(up); r[0] = Math.min(r[0], X - hx); r[1] = Math.max(r[1], X + hx); r[2] = Math.min(r[2], Y - hy); r[3] = Math.max(r[3], Y + hy); } return r; }
    const small = () => W < 640;
    function frame() {
      axes(); const r = extent(M), px = small() ? [10, 24] : [Math.min(150, W * 0.09), 34], X = (r[0] + r[1]) / 2, Y = (r[2] + r[3]) / 2;
      const s = (Math.max((r[1] - r[0]) / (W - 2 * px[0]), (r[3] - r[2]) / (H - 2 * px[1])) * mix(1.25, 1, ease(clamp(S.k * 1.4)))) / S.zoom;     // mm on one pixel, a little air round the closed hand
      cam.left = (-W * s) / 2; cam.right = (W * s) / 2; cam.top = (H * s) / 2; cam.bottom = (-H * s) / 2; cam.updateProjectionMatrix();
      cam.position.copy(side).multiplyScalar(X).addScaledVector(up, Y).addScaledVector(dir, 2500); cam.up.copy(up); tmp.copy(cam.position).sub(dir); cam.lookAt(tmp); cam.updateMatrixWorld(); frame.s = s; frame.X = X; frame.Y = Y;
      key.position.copy(side).multiplyScalar(-0.55).addScaledVector(up, 1).addScaledVector(dir, 0.75); rim.position.copy(side).multiplyScalar(0.9).addScaledVector(up, 0.35).addScaledVector(dir, -0.25);
    }
    const screen = (v) => [W / 2 + (v.dot(side) - frame.X) / frame.s, H / 2 - (v.dot(up) - frame.Y) / frame.s];

    // ---- names with their lines
    let tags = [];
    function nameTags() {
      lines.replaceChildren(); names.replaceChildren();
      tags = NAMES[S.hand].filter((q) => !small() || !q[5]).map(([id, sd, text, dx, dy, , phone]) => { const [n, k = 1] = id.split("#"), p = M.items.filter((q) => M.d.parts[q.part].id === n && (!sd || q.side === sd))[k - 1]; if (!p) return null; const e = el("span", {}, text), l = document.createElementNS(NSV, "path"); names.append(e); lines.append(l); return { p, e, l, at: small() && phone || [dx, dy], w: 0 }; }).filter(Boolean);
      for (const t of tags) t.w = t.e.offsetWidth;
    }
    function drawTags() {
      const a = clamp((S.k - 0.82) / 0.16), z = Math.min(1.1, 1 / frame.s / 1.25) * (small() ? 0.95 : 1); names.style.opacity = lines.style.opacity = a; if (!a) return;
      const put = (t, X, Y) => { t.X = clamp(X, t.w / 2 + 8, W - t.w / 2 - 8); t.Y = clamp(Y, 14, H - 14); t.end = t.X + (t.at[0] < 0 ? t.w / 2 + 4 : -t.w / 2 - 4); };   // X, Y: middle of the text, end: where its line stops
      for (const t of tags) { [t.x, t.y] = screen(t.p.now); put(t, t.x + t.at[0] * z + (t.at[0] < 0 ? -t.w : t.w) / 2, t.y + t.at[1] * z); }
      for (let n = 0; n < 3; n++) for (const t of tags) for (const q of tags) if (q !== t) {          // a name steps aside for another name and for its line
        if (Math.abs(q.X - t.X) < (q.w + t.w) / 2 + 6 && Math.abs(q.Y - t.Y) < 23) put(q, q.X, t.Y + (q.Y < t.Y ? -23 : 23));
        const L = Math.hypot(t.end - t.x, t.Y - t.y) || 1, ux = (t.end - t.x) / L, uy = (t.Y - t.y) / L, vx = q.X - t.x, vy = q.Y - t.y, along = vx * ux + vy * uy, off = vy * ux - vx * uy, far = Math.abs(ux) * q.w / 2 + Math.abs(uy) * 11, room = Math.abs(uy) * q.w / 2 + Math.abs(ux) * 11 + 4 - Math.abs(off);
        if (room > 0 && along > -far && along < L + far) put(q, q.X - uy * (off < 0 ? -room : room), q.Y + ux * (off < 0 ? -room : room));
      }
      for (const t of tags) { t.e.style.transform = `translate(${Math.round(t.X - t.w / 2)}px,${Math.round(t.Y)}px) translateY(-50%)`; t.l.setAttribute("d", `M${t.x.toFixed(1)} ${t.y.toFixed(1)}L${t.end.toFixed(1)} ${t.Y.toFixed(1)}`); }
    }

    // ---- drawing: only when something changes, only on screen
    function wake() { if (!asked && near && !document.hidden && M) { asked = true; requestAnimationFrame(tick); } }
    function tick(now) {
      asked = false; const dt = last ? now - last : 16; last = now; let busy = false;
      if (S.play && !held) busy = beat(now, dt);
      if (glide) { const f = clamp((now - glide.t) / glide.ms), e = ease(f); for (const k in glide.to) S[k] = mix(glide.from[k], glide.to[k], e); slider.value = S.k * 100; if (f >= 1) glide = null; busy = true; }
      if (!held && Math.hypot(...spin) > 0.02) { S.az += spin[0]; S.el = clamp(S.el + spin[1], -20, 80); spin = spin.map((v) => v * 0.92); busy = true; }
      pose(M, S.open); if (Math.abs(S.open - OPEN) > 0.01 && S.k > 0) S.open = OPEN; place(M, S.k); frame(); gl.render(sc, cam); drawTags(); api.frames = (api.frames || 0) + 1; api.ms = dt;
      if (busy) wake(); else last = 0;
    }
    new IntersectionObserver((e) => { near = e.at(-1).isIntersecting; last = 0; wake(); }).observe(stage);
    document.addEventListener("visibilitychange", () => { last = 0; wake(); });
    new ResizeObserver(() => { const was = small(); W = stage.clientWidth; H = stage.clientHeight; if (!W || !H) return; gl.setSize(W, H, false); lines.setAttribute("viewBox", `0 0 ${W} ${H}`); if (M) { if (small() !== was) nameTags(); else for (const t of tags) t.w = t.e.offsetWidth; frame(); wake(); } }).observe(stage);

    // ---- mouse, finger, keys
    const ray = new T.Raycaster(), P = new T.Vector2(); let down = null, touch = new Map(), pinch = 0, moved = null;
    function under(e, reach) { // the part at this place, or a small one very near to it
      const r = cv.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; ray.setFromCamera(P.set((x / W) * 2 - 1, 1 - (y / H) * 2), cam);
      let best = null, d = reach; for (const p of M.items) { if (Math.max(p.size.x, p.size.y, p.size.z) / frame.s > 34) continue; const [a, c] = screen(p.now), q = Math.hypot(a - x, c - y); if (q < d) { d = q; best = p; } } if (best && d < 7) return best.part;
      const hit = ray.intersectObjects(M.items.map((p) => p.o), false)[0]; return hit ? M.items[hit.object.userData.item].part : best?.part ?? null;
    }
    cv.addEventListener("pointermove", (e) => {
      if (touch.has(e.pointerId)) touch.set(e.pointerId, [e.clientX, e.clientY]);
      if (touch.size === 2) { const [a, c] = [...touch.values()], q = Math.hypot(a[0] - c[0], a[1] - c[1]); if (pinch) S.zoom = clamp((S.zoom * q) / pinch, 0.6, 6); pinch = q; return wake(); }
      if (down) { const dx = e.clientX - down.x, dy = e.clientY - down.y; if (!down.drag && Math.hypot(e.clientX - down.x0, e.clientY - down.y0) < 5) return; down.drag = true; held = true; cv.classList.add("is-held"); stop(); spin = [-dx * 0.35, dy * 0.25]; S.az += spin[0]; S.el = clamp(S.el + spin[1], -20, 80); down.x = e.clientX; down.y = e.clientY; return wake(); }
      if (e.pointerType === "mouse" && !moved) moved = requestAnimationFrame(() => { moved = null; if (M && !down) { const i = under(e, 14); cv.style.cursor = i == null ? "grab" : "pointer"; hover(i); } });
    });
    cv.addEventListener("pointerdown", (e) => { touch.set(e.pointerId, [e.clientX, e.clientY]); pinch = 0; if (e.isPrimary) { down = { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY }; spin = [0, 0]; glide = null; try { cv.setPointerCapture(e.pointerId); } catch {} } });
    const up2 = (e, ok) => { touch.delete(e.pointerId); if (!e.isPrimary) return; const d = down; down = null; held = false; cv.classList.remove("is-held"); if (ok && d && !d.drag && touch.size === 0) { const i = under(e, e.pointerType === "mouse" ? 14 : 24); choose(i === S.pin ? null : i); } wake(); };
    cv.addEventListener("pointerup", (e) => up2(e, true)); cv.addEventListener("pointercancel", (e) => up2(e, false)); cv.addEventListener("pointerleave", (e) => { if (!down && e.pointerType === "mouse" && !card.contains(e.relatedTarget)) hover(null); });
    card.addEventListener("pointerleave", () => hover(null));
    stage.addEventListener("wheel", (e) => { if (!e.ctrlKey && !e.metaKey) return; e.preventDefault(); stop(); S.zoom = clamp(S.zoom * Math.exp(-e.deltaY * 0.002), 0.6, 6); wake(); }, { passive: false }); // the wheel alone scrolls the page
    cv.addEventListener("keydown", (e) => {
      const k = { ArrowLeft: () => (S.az -= 8), ArrowRight: () => (S.az += 8), ArrowUp: () => (S.el = clamp(S.el + 6, -20, 80)), ArrowDown: () => (S.el = clamp(S.el - 6, -20, 80)), "+": () => (S.zoom = clamp(S.zoom * 1.15, 0.6, 6)), "=": () => (S.zoom = clamp(S.zoom * 1.15, 0.6, 6)), "-": () => (S.zoom = clamp(S.zoom / 1.15, 0.6, 6)), r: home, " ": () => (S.play ? stop() : start()) }[e.key];
      if (k && !e.ctrlKey && !e.metaKey && !e.altKey) { e.preventDefault(); if (e.key !== " " && e.key !== "r") stop(); k(); wake(); }
    });
    const move = (to, ms = 900) => { spin = [0, 0]; const from = {}; for (const k in to) from[k] = S[k]; if (calm.matches) { Object.assign(S, to); slider.value = S.k * 100; } else glide = { t: performance.now(), ms, from, to }; wake(); };
    return {
      wake, model: () => M, gl,
      to: (k) => move({ k }, 1600), home() { const [az, e] = first(), near360 = Math.round((S.az - az) / 360) * 360; S.az -= near360; move({ az, el: e, zoom: 1 }); },
      light(on) { api.lit = !!on; if (!M) return; for (const p of M.items) { p.o.material = !on ? p.mat : on.has(p.part) ? hot : ghost(p.mat); p.o.renderOrder = on && !on.has(p.part) ? 1 : 0; } wake(); },
      async show() { const h = S.hand; if (!models[h]) wait.hidden = false; const m = await model(h); wait.hidden = true; if (h !== S.hand) return; if (M) M.top.visible = M.trail.visible = false; M = m; M.top.visible = true; looks(); nameTags(); mark(); if (!S.play && S.k < 0.02 && !S.touched) S.k = 1; wake(); },
    };
  }
}
