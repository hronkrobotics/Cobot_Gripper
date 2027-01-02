// The build guide: the 3D model of the hand grows step by step, beside it the words, parts, tools and pictures of the step.
//   import { mountBuild } from "./js/viewer.js";  mountBuild(document.querySelector("#build"));
// Address: build.html?hand=rail&step=4. What is done is kept in this browser only.
import { HANDS, at, clamp, el, grams, how, links, load, model as loadModel, plain, pose, price, style, three, tint, world } from "./model3d.js";

const dot = (s) => (/[.?]$/.test(s) ? s : s + "."), VIEW = [58, 17], KEY = "olga-build", ease = (x) => 1 - (1 - x) ** 3;

export async function mountBuild(root) {
  style();
  const $ = (s) => root.querySelector(s), ask = new URLSearchParams(location.search), calm = matchMedia("(prefers-reduced-motion: reduce)"), conf = await load("data/config.json");
  let done = {}; try { done = JSON.parse(localStorage.getItem(KEY)) || {}; } catch {}
  const keep = () => { try { localStorage.setItem(KEY, JSON.stringify(done)); } catch {} };
  const S = { hand: HANDS.includes(ask.get("hand")) ? ask.get("hand") : done.hand || "link", step: 0, open: 70, part: null };
  let D, T3 = null;
  const ofHand = () => (done[S.hand] ??= { done: [], at: 0 });

  // ---- words
  const button = (text, on, a = {}) => el("button", { type: "button", class: "small", ...a, onclick: on }, text);
  const stage = $(".b3d-stage"), wait = $(".wait"), panel = $(".b3d-panel"), dots = $(".b3d-dots"), open = $("#b3d-open"), out = $(".b3d-mm");
  const units = (t) => t.replace(/(\d) (?=(?:mm|cm|m|N|V|A|s|kg|g)\b)/g, "$1\u00a0").replace(/\u00a0N m\b/g, "\u00a0N\u00a0m").replace(/(M[\d.]+) x (?=\d)/g, "$1\u00a0x\u00a0");      // a number and its unit stay on one line, a screw size too
  const coded = (t) => t.split("`").map((q, i) => (i % 2 ? el("code", {}, q) : units(q)));                       // `listen` in steps.json is a command to type
  const ref = (a, t) => el("a", { href: a, ...(a.startsWith("http") ? { target: "_blank", rel: "noopener" } : {}) }, ...coded(t));
  let toLink = [];                                          // [phrase, address] of this step, each phrase becomes a link where it stands first
  function words(t) {
    const hit = toLink.filter(([w]) => t.includes(w)).sort(([a], [b]) => b.length - a.length)[0]; if (!hit) return coded(t);
    toLink = toLink.filter((q) => q !== hit); const i = t.indexOf(hit[0]); return [...words(t.slice(0, i)), ref(hit[1], hit[0]), ...words(t.slice(i + hit[0].length))];
  }
  // what the step needs. The numbers are the ones in the pictures
  function parts(s) {
    if (!s.rows.length) return "";
    return el("details", { class: "b3d-parts", open: s.rows.length < 9 }, el("summary", {}, "Parts for this step"), el("ul", {}, ...s.rows.map(([no, name, c, from, i, link]) => {
      const p = D.parts[i], line = [el("i", {}, no), el("span", {}, link ? ref(link, name) : name || p.name, from ? el("small", {}, ` ${/^(step|tools)/.test(from) ? "from " + from.replace("tools", "the tools") : from}`) : ""), el("b", {}, /^\d+$/.test(c) ? `${c}\u00a0\u00d7` : String(c))];
      if (!p) return el("li", { class: "b3d-row" }, ...line);
      const b = button("", () => pick(S.part === i ? null : i), { "aria-pressed": "false", "data-i": i }); b.append(...line); return el("li", {}, b, el("p", { hidden: true }, `${p.does} ${how(p)}, ${grams(p)}${c > 1 ? " each" : ""}.${price(p) ? " " + price(p) + "." : ""} `, ...links(conf, p).flatMap((a) => [a, " "])));
    })), s.pics.length && s.rows.some(([no]) => no) ? el("p", {}, "The pictures use the same numbers.") : "");
  }
  const picture = (s, [f, w, h, t]) => el("figure", {}, el("a", { href: at(`img/steps/${f}`) }, el("img", { src: at(`img/steps/${f}`), width: w, height: h, loading: "lazy", alt: t || `Step ${s.n}: ${s.title}` })), t ? el("figcaption", {}, t) : "");
  // the parts of a step, each with its pictures and its actions. A line that begins with "Careful, " belongs to the action before it
  function actions(s) {
    return s.do.flatMap(([letter, title, list]) => {
      const ol = el("ol", { class: "b3d-do" }), before = [];
      for (const t of list) {
        if (!t.startsWith("Careful, ")) ol.append(el("li", {}, ...words(t)));
        else { const note = el("p", {}, el("strong", {}, "Careful: "), ...words(t[9].toUpperCase() + t.slice(10))); ol.lastChild ? ol.lastChild.append(note) : before.push(note); }
      }
      return [title ? el("h3", {}, `${s.n}${letter}. ${title[0].toUpperCase()}${title.slice(1)}`) : "", ...s.pics.filter((q) => q[4] === letter).map((q) => picture(s, q)), ...before, ol];
    });
  }
  function write() {
    const n = D.steps.length, s = D.steps[S.step - 1], me = ofHand(), name = conf[S.hand].name;
    root.dataset.hand = S.hand; for (const e of root.querySelectorAll("[data-hand]")) e.tagName === "BUTTON" ? e.setAttribute("aria-pressed", String(e.dataset.hand === S.hand)) : (e.hidden = e.dataset.hand !== S.hand);
    dots.replaceChildren(...D.steps.map((q, i) => el("li", {}, button(me.done.includes(i + 1) ? "\u2713" : String(i + 1), () => go(i + 1), { "aria-current": i + 1 === S.step ? "step" : null, class: me.done.includes(i + 1) ? "small is-done" : "small", title: q.title, "aria-label": `Step ${i + 1}: ${q.title}${me.done.includes(i + 1) ? ", done" : ""}` }))));
    const next = me.done.length ? Math.min(n, Math.max(...me.done) + 1) : 1;
    if (!s) panel.replaceChildren(
      el("p", {}, me.done.length ? `${me.done.length} of ${n} steps done` : `${n} steps`), el("h2", {}, `Build ${name}`),
      el("p", {}, "Go through the steps one by one. The model shows where every new part goes, new parts are colored. Your progress stays in this browser."),
      el("ol", { class: "b3d-index" }, ...D.steps.map((q, i) => el("li", { class: me.done.includes(i + 1) ? "is-done" : null }, button(q.title, () => go(i + 1)), el("small", {}, q.minutes ? `${q.minutes} min` : "")))),
      el("p", { class: "b3d-go" }, button(me.done.length ? `Go on with step ${next}` : "Start with step 1", () => go(next), { class: "button" }), me.done.length ? button("Start over", () => { done[S.hand] = { done: [], at: 0 }; keep(); write(); }) : ""));
    else {
      const ok = me.done.includes(S.step); toLink = s.links || [];
      panel.replaceChildren(
        el("p", {}, `Step ${S.step} of ${n}${s.minutes ? `, about ${s.minutes} minutes` : ""}`), el("h2", { tabindex: "-1" }, s.title),
        s.warn ? el("div", { class: "b3d-warn" }, el("strong", {}, "Careful"), el("p", {}, ...words(s.warn))) : "", parts(s),
        s.tools?.length ? el("details", { class: "b3d-parts" }, el("summary", {}, `Tools for this step (${s.tools.length})`), el("ul", { class: "is-plain" }, ...s.tools.map((t) => el("li", {}, t)))) : "",
        s.torque ? el("p", {}, el("strong", {}, "How tight: "), units(dot(s.torque))) : "",
        ...actions(s), s.check ? el("p", {}, el("strong", {}, "Good when: "), ...words(dot(s.check))) : "",
        el("p", { class: "b3d-go" }, button(ok ? (S.step === n ? "Done" : "Next step") : S.step === n ? "Finish" : "Done, next step", () => { if (!ok) { me.done.push(S.step); keep(); } go(S.step === n ? 0 : S.step + 1, true); }, { class: "button" }), button("Back", () => go(S.step - 1, true)), ok ? button("Not done yet", () => { me.done = me.done.filter((q) => q !== S.step); keep(); write(); }) : ""));
    }
    wait.textContent = T3 ? "" : wait.textContent; mm();
    if (!T3 && root.classList.contains("is-still")) flat();
  }
  const mm = () => { open.value = S.open; out.textContent = `${Math.round(S.open)} mm`; };
  function flat() { const s = D.steps[S.step - 1], f = s?.pics[0]?.[0]; let i = stage.querySelector("img"); if (!i) stage.prepend((i = el("img"))); i.src = at(f ? `img/steps/${f}` : `img/exploded_${S.hand}.webp`); i.alt = s ? `Step ${s.n}: ${s.title}` : `All parts of ${conf[S.hand].name}`; }
  function pick(i) { S.part = i; panel.querySelectorAll("[data-i]").forEach((b) => { const on = +b.dataset.i === i; b.setAttribute("aria-pressed", String(on)); b.nextElementSibling.hidden = !on; }); T3?.paint(); }
  function go(n, scroll) {
    const old = S.step; S.step = clamp(n, 0, D.steps.length); S.part = null; const s = D.steps[S.step - 1]; S.open = s ? s.open ?? S.open : 70; ofHand().at = S.step; done.hand = S.hand; keep();
    history.replaceState(null, "", `?hand=${S.hand}${S.step ? `&step=${S.step}` : ""}`); write(); T3?.step(S.step > old);
    if (scroll) { root.querySelector(".b3d").scrollIntoView({ block: "start", behavior: calm.matches ? "auto" : "smooth" }); panel.scrollTop = 0; panel.querySelector("h2")?.focus({ preventScroll: true }); }
  }
  async function show(h, n) { S.hand = h; D = await load(`data/${h}.json`); S.step = clamp(n ?? ofHand().at ?? 0, 0, D.steps.length); S.part = null; S.open = D.steps[S.step - 1]?.open ?? 70; open.min = D.open[0]; open.max = D.open.at(-1); done.hand = h; keep(); write(); await T3?.show(); }
  for (const b of root.querySelectorAll("button[data-hand]")) b.addEventListener("click", () => { show(b.dataset.hand).then(() => history.replaceState(null, "", `?hand=${S.hand}${S.step ? `&step=${S.step}` : ""}`)); });
  open.addEventListener("input", () => { S.open = +open.value; mm(); T3?.wake(); });
  $("[data-do=turn]").addEventListener("click", () => T3?.turn(180)); $("[data-do=home]").addEventListener("click", () => T3?.look(true));

  await show(S.hand, ask.has("step") ? +ask.get("step") : undefined);
  const api = (root.build = { state: S, go, show, pick, ready: null });
  try { wait.textContent = "Loading the 3D model"; T3 = await scene(await three()); await T3.show(); wait.textContent = ""; root.classList.add("is-live"); }
  catch (e) { console.warn("3D view off:", e.message); T3 = null; wait.textContent = ""; root.classList.add("is-still"); flat(); }
  api.ready = true; return api;

  // ---- the scene
  async function scene(T) {
    const gl = new T.WebGLRenderer({ antialias: true, alpha: true }), cv = gl.domElement, V = (...a) => new T.Vector3(...a), css = (n) => getComputedStyle(root).getPropertyValue(n).trim();
    gl.setPixelRatio(Math.min(devicePixelRatio, 2)); gl.toneMapping = T.ACESFilmicToneMapping;
    const sc = new T.Scene(), cam = new T.PerspectiveCamera(24, 1, 10, 6000), orbit = new T.OrbitControls(cam, cv), sun = new T.DirectionalLight("#fff", 2.2); sc.environment = new T.PMREMGenerator(gl).fromScene(new T.RoomEnvironment(), 0.03).texture; sc.add(sun, sun.target);
    orbit.enableDamping = !calm.matches; orbit.dampingFactor = 0.12; orbit.enablePan = false; orbit.minDistance = 90; orbit.maxDistance = 2500; orbit.maxPolarAngle = 2.6;
    cv.style.touchAction = "pan-y"; cv.tabIndex = 0; cv.setAttribute("role", "application"); cv.setAttribute("aria-label", "3D model of the hand at this step. Arrow keys turn it, plus and minus zoom."); stage.prepend(cv);
    stage.addEventListener("wheel", (e) => { if (!e.ctrlKey && !e.metaKey) e.stopImmediatePropagation(); }, { capture: true });         // the wheel alone scrolls the page
    const fresh = new T.MeshStandardMaterial({ roughness: 0.45, metalness: 0.05 }), chosen = new T.MeshStandardMaterial({ roughness: 0.4, metalness: 0.05 }), ghosts = new Map(), made = {};
    let M = null, now = 70, move = null, fly = null, asked = false, near = true;
    function looks() {
      gl.toneMappingExposure = 1; sc.environmentIntensity = 0.85; fresh.color.set(css("--hand-link")); chosen.color.set(css("--link"));
      for (const m of Object.values(made)) tint(m); for (const [m, g] of ghosts) g.color.copy(m.color); wake();
    }
    const ghost = (m) => { if (!ghosts.has(m)) { const g = m.clone(); g.transparent = true; g.opacity = 0.16; g.depthWrite = false; ghosts.set(m, g); } return ghosts.get(m); };
    function paint() {
      for (const p of M.items) { const isNew = S.step && p.step === S.step, i = S.part; p.o.visible = !S.step || p.step <= S.step; p.o.material = i != null ? (p.part === i && (isNew || !S.step) ? chosen : ghost(p.mat)) : isNew ? fresh : p.mat; p.o.renderOrder = i != null && p.part !== i ? 1 : 0; }
      wake();
    }
    const tmp = V();
    function place(t) { let k = 0; if (move) { const f = Math.min(1, (t - move) / 900); k = 1 - ease(f); if (f >= 1) move = null; } for (const p of M.items) { p.o.position.copy(p.home); if (k && p.come && p.step === S.step) p.o.position.addScaledVector(p.come, k); } return !!move; }
    function frame(az, up, zoom = 1) { // a camera place that shows the whole hand over its whole way
      const [lo, hi] = M.d.box, b = new T.Box3().setFromPoints([world(T, lo), world(T, hi)]), c = b.getCenter(V()), a = (az * Math.PI) / 180, e = (up * Math.PI) / 180, dir = V(Math.cos(e) * Math.cos(a), Math.sin(e), -Math.cos(e) * Math.sin(a)), side = V(0, 1, 0).cross(dir).normalize(), top = dir.clone().cross(side), h = Math.tan((cam.fov * Math.PI) / 360), w = h * cam.aspect;
      let far = 0; for (let i = 0; i < 8; i++) { const q = V(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z).sub(c); far = Math.max(far, q.dot(dir) + Math.max(Math.abs(q.dot(side)) / w, Math.abs(q.dot(top)) / h)); }
      return { t: c, p: dir.multiplyScalar(far * 1.02 * zoom).add(c) };
    }
    const ball = (p, t) => new T.Spherical().setFromVector3(p.clone().sub(t));
    function to(f, at1) { if (at1 || calm.matches) { cam.position.copy(f.p); orbit.target.copy(f.t); fly = null; } else fly = { p: cam.position.clone(), t: orbit.target.clone(), to: f, at: performance.now() }; wake(); }
    function flying(t) { const k = Math.min(1, (t - fly.at) / 800), e = ease(k), a = ball(fly.p, fly.t), b = ball(fly.to.p, fly.to.t), d = Math.atan2(Math.sin(b.theta - a.theta), Math.cos(b.theta - a.theta)); orbit.target.lerpVectors(fly.t, fly.to.t, e); cam.position.setFromSpherical(new T.Spherical(a.radius + (b.radius - a.radius) * e, a.phi + (b.phi - a.phi) * e, a.theta + d * e)).add(orbit.target); if (k >= 1) fly = null; }
    function look(slow) { const s = M.d.steps[S.step - 1], v = s?.view || (s?.back ? [VIEW[0] - 180, VIEW[1]] : VIEW); to(frame(v[0], v[1], v[2] || 1), !slow); }
    const turn = (az, up = 0) => { const s = ball(cam.position, orbit.target); s.theta += (az * Math.PI) / 180; s.phi = clamp(s.phi - (up * Math.PI) / 180, 0.05, 2.6); to({ t: orbit.target.clone(), p: V().setFromSpherical(s).add(orbit.target) }, Math.abs(az) < 90); };
    const zoom = (f) => { const v = cam.position.clone().sub(orbit.target); v.setLength(clamp(v.length() * f, orbit.minDistance, orbit.maxDistance)); fly = null; cam.position.copy(orbit.target).add(v); wake(); };
    function wake() { if (!asked && near && !document.hidden && M) { asked = true; requestAnimationFrame(tick); } }
    function tick(t) {
      asked = false; let busy = false; const d = S.open - now; if (Math.abs(d) < 0.05 || calm.matches) now = S.open; else { now += d * 0.2; busy = true; }
      pose(M, now); if (place(t)) busy = true; if (fly) { flying(t); busy = true; } if (orbit.update()) busy = true;
      sun.target.position.copy(orbit.target); sun.position.copy(cam.position).sub(orbit.target).normalize().add(tmp.set(-0.45, 1.1, 0.1)).multiplyScalar(500).add(orbit.target); gl.render(sc, cam); if (busy) wake();
    }
    orbit.addEventListener("start", () => { fly = null; }); orbit.addEventListener("change", wake); document.addEventListener("visibilitychange", wake);
    new IntersectionObserver((e) => { near = e.at(-1).isIntersecting; wake(); }, { rootMargin: "50px" }).observe(stage);
    new ResizeObserver(() => { const w = stage.clientWidth, h = stage.clientHeight; if (!w || !h) return; const was = cam.aspect; gl.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); if (M && Math.abs(was - cam.aspect) > 0.02) look(false); wake(); }).observe(stage);
    cv.addEventListener("keydown", (e) => { const k = { ArrowLeft: () => turn(-10), ArrowRight: () => turn(10), ArrowUp: () => turn(0, 8), ArrowDown: () => turn(0, -8), "+": () => zoom(1 / 1.15), "=": () => zoom(1 / 1.15), "-": () => zoom(1.15) }[e.key]; if (k && !e.ctrlKey && !e.metaKey && !e.altKey) { e.preventDefault(); k(); } });
    const ray = new T.Raycaster(); let down = null;           // a click on a new part opens it in the list
    cv.addEventListener("pointerdown", (e) => { down = [e.clientX, e.clientY]; });
    cv.addEventListener("pointerup", (e) => { if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 6) return; const r = cv.getBoundingClientRect(); ray.setFromCamera(new T.Vector2(((e.clientX - r.left) / r.width) * 2 - 1, 1 - ((e.clientY - r.top) / r.height) * 2), cam); const hit = ray.intersectObjects(M.items.filter((p) => p.o.visible && (!S.step || p.step === S.step)).map((p) => p.o), false)[0], i = hit && M.items[hit.object.userData.item].part; if (S.step) { pick(i == null || i === S.part ? null : i); if (S.part != null) panel.querySelector(".b3d-parts").open = true; } });
    return {
      wake, paint, turn, look, model: () => M,
      async show() { const h = S.hand, m = (made[h] = await loadModel(T, h)); if (h !== S.hand) return; if (M) M.top.visible = false; M = m; sc.add(M.top); M.top.visible = true; now = S.open; move = null; looks(); paint(); look(false); },
      step(forward) {
        const s = M.d.steps[S.step - 1]; move = null;
        if (forward && s && !calm.matches) { // new parts come in from the side they move out to in the exploded view, or from where the step says
          pose(M, S.open); M.top.updateMatrixWorld(true); const from = s.from && world(T, s.from).normalize();
          for (const p of M.items) if (p.step === S.step) { let v = V(...p.away); if (from) v = from.clone().transformDirection(p.o.parent.matrixWorld.clone().invert()); if (v.length() < 1) v = V(0, 0, 1); p.come = v.setLength(70); } move = performance.now();
        }
        look(true); paint();
      },
    };
  }
}
