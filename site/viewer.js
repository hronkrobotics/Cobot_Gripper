// The 3D model: two grippers, opening, build steps, exploded view, colors, part names.
// Data: data/<id>.json and models/<id>.glb, both written by tools/export_site_data.py. three.js is loaded only when the model comes near the screen.
const SIDES = ["link", "rail"], MODES = ["real", "same", "made"];
const MADE = { printed: "Printed", machined: "Machined", bought: "Bought" };
const VIEW = { az: 58, el: 17 };                    // first look: from the front (+Y) and the right, degrees
const at = (f) => new URL(f, import.meta.url);

/** value of a list with even spacing at place t (0 ... n-1), smooth curve through all points */
export function curve(a, t) {
  const n = a.length - 1, i = Math.max(0, Math.min(n - 1, Math.floor(t))), f = t - i, p1 = a[i], p2 = a[i + 1], p0 = i ? a[i - 1] : 2 * p1 - p2, p3 = i + 2 <= n ? a[i + 2] : 2 * p2 - p1;
  return p1 + 0.5 * f * (p2 - p0 + f * (2 * p0 - 5 * p1 + 4 * p2 - p3 + f * (3 * (p1 - p2) + p3 - p0)));
}

export async function start(config) {
  const root = document.getElementById("viewer"), $ = (s) => root.querySelector(s), $$ = (s) => [...root.querySelectorAll(s)];
  const stage = $(".stage"), wait = $(".wait"), ask = new URLSearchParams(location.search), shot = ask.has("shot");
  if (shot) document.documentElement.classList.add("shot");
  const calm = shot || matchMedia("(prefers-reduced-motion: reduce)").matches;
  const S = { g: SIDES.includes(ask.get("g")) ? ask.get("g") : SIDES[0], open: +(ask.get("open") ?? 70), apart: +(ask.get("apart") ?? 0) / 100, step: +(ask.get("step") ?? 0), mode: MODES.includes(ask.get("c")) ? ask.get("c") : "real", part: null }; S.wish = S.open;
  const D = {}; let scene3d = null, playing = false;
  const data = async (g) => (D[g] ??= await fetch(at(`data/${g}.json`)).then((r) => { if (!r.ok) throw new Error(`no data for ${g}`); return r.json(); }));

  // ---- texts and controls
  const color = (name) => getComputedStyle(document.documentElement).getPropertyValue("--" + name).trim();
  const classes = (d) => S.mode === "same"
    ? [["same", "Same in both grippers", (p) => p.both], [S.g, `Only in the ${config[S.g].short} version`, (p) => !p.both]]
    : [["rail", MADE.printed, (p) => p.made === "printed"], ["same", MADE.machined, (p) => p.made === "machined"], ["link", MADE.bought, (p) => p.made === "bought"]];
  function texts() {
    const d = D[S.g], n = d.steps.length, s = d.steps[S.step - 1], set = (q, t) => { const e = $(q); e.textContent = t || ""; e.hidden = !t; };
    root.classList.toggle("g-rail", S.g === "rail"); root.classList.toggle("g-link", S.g === "link");
    for (const b of $$("[data-g]")) b.setAttribute("aria-pressed", b.dataset.g === S.g);
    for (const b of $$("[data-c]")) b.setAttribute("aria-pressed", b.dataset.c === S.mode);
    $(".sample").hidden = !(d.sample || config.draft); $("[data-c=same]").hidden = !d.parts.some((p) => p.both != null);   // no comparison while one of the two is a sample
    const r = $(".steps"); r.max = n; r.value = S.step; r.setAttribute("aria-valuetext", s ? `Step ${S.step}: ${s.title}` : "Finished gripper");
    $(".count").textContent = s ? `Step ${S.step} of ${n}` : "Finished gripper";
    $(".step-title").textContent = s ? s.title : "Build it step by step";
    $(".step-text").textContent = s ? s.text : `${d.items.length} parts in ${n} steps. Move the slider or press the button. New parts turn blue as they go on.`;
    set(".step-warn", s?.warn); set(".step-tools", s && [s.tools?.length && "Tools: " + s.tools.join(", "), s.torque && "Torque: " + s.torque].filter(Boolean).join(". "));
    $(".prev").disabled = S.step === 0; $(".next").textContent = S.step === n ? "Finished gripper" : S.step ? "Next step" : "Start building";
    const o = $("#opening"); o.min = d.open[0]; o.max = d.open.at(-1);
    const L = $(".legend"); L.hidden = S.mode === "real";
    L.replaceChildren(...(L.hidden ? [] : classes(d).map(([c, t, f]) => { const li = document.createElement("li"), k = document.createElement("span"), b = document.createElement("b"); k.className = "key"; k.style.background = `var(--${c})`; const hit = d.parts.filter(f); b.textContent = `${hit.reduce((q, p) => q + p.n, 0)} parts`; li.append(k, t, b); return li; })));
    if (!scene3d) $(".still").src = S.step ? `site/img/still_${S.g}_${String(S.step).padStart(2, "0")}.webp` : `site/img/still_${S.g}.webp`;
    sliders(); picked();
  }
  function sliders() {
    const o = $("#opening"), a = $("#apart"); o.value = S.open; a.value = S.apart * 100;
    $(".opening-out").textContent = `${Math.round(S.open)} mm`; $(".apart-out").textContent = `${Math.round(S.apart * 100)} %`; o.setAttribute("aria-valuetext", `${Math.round(S.open)} millimeters`);
  }
  function picked() {
    const p = S.part != null && D[S.g].parts[S.part]; $(".picked").hidden = !p; if (!p) return;
    $(".picked-name").textContent = p.name;
    $(".picked-text").textContent = `${[p.mat.replace(/, printed.*/, ""), MADE[p.made]].filter(Boolean).join(", ").replace(/, .*/, (t) => t.toLowerCase())}. ${p.n === 1 ? "One" : p.n} in the gripper, ${p.g < 1 ? p.g : p.g < 10 ? p.g.toFixed(1) : Math.round(p.g)} g${p.n > 1 ? " each" : ""}. ${p.both == null ? "" : p.both ? "Same in both grippers." : `Only in the ${config[S.g].short} version.`}`;
  }
  function partList() {
    const d = D[S.g], known = d.parts.some((p) => p.both != null), tr = (cells, tag) => { const r = document.createElement("tr"); cells.forEach(([t, c]) => { const e = document.createElement(tag); if (c) e.className = c; e.append(t); r.append(e); }); return r; };
    const T = $(".parts"), head = document.createElement("thead"), body = document.createElement("tbody");
    head.append(tr([["Part"], ["Count", "num"], ["Material"], ["Made"], ...(known ? [["In both"]] : [])], "th"));
    d.parts.map((p, i) => [p, i]).sort((a, b) => ["machined", "printed", "bought"].indexOf(a[0].made) - ["machined", "printed", "bought"].indexOf(b[0].made) || a[0].name.localeCompare(b[0].name, "en", { numeric: true })).forEach(([p, i]) => {
      const b = document.createElement("button"), s = document.createElement("span"); b.type = "button"; b.textContent = s.textContent = p.name; s.className = "plain"; b.addEventListener("click", () => { pick(S.part === i ? null : i); stage.scrollIntoView({ block: "nearest" }); });
      const w = document.createElement("span"); w.append(b, s); body.append(tr([[w], [String(p.n), "num"], [p.mat.replace(/, printed.*/, "")], [MADE[p.made]], ...(known ? [[p.both ? "yes" : ""]] : [])], "td"));
    });
    T.replaceChildren(head, body);
  }
  async function show(g) {
    playing = false; label();
    try { await data(g); } catch (e) { wait.textContent = "The data of this gripper is not here yet."; return; }
    const other = g !== S.g; S.g = g; S.part = null; if (other) S.step = 0;
    S.step = Math.max(0, Math.min(D[g].steps.length, S.step)); S.open = Math.max(D[g].open[0], Math.min(D[g].open.at(-1), S.open));
    texts(); partList(); await scene3d?.show();
  }
  function step(n) { const d = D[S.g], old = S.step; S.step = Math.max(0, Math.min(d.steps.length, n)); S.part = null; playing = false; label(); const s = d.steps[S.step - 1]; S.open = s?.open ?? S.wish; if (S.step) S.apart = 0; texts(); scene3d?.step(S.step === old + 1); }
  function pick(i) { S.part = i; picked(); scene3d?.paint(); }
  const label = () => { $(".play").textContent = playing ? "Stop" : "Open and close"; };

  if (S.mode === "same" && !(await Promise.all(SIDES.map(data)).catch(() => [])).some((d) => d.parts.some((p) => p.both != null))) S.mode = "real";
  $$("[data-g]").forEach((b) => b.addEventListener("click", () => show(b.dataset.g)));
  $$("[data-c]").forEach((b) => b.addEventListener("click", () => { S.mode = b.dataset.c; texts(); scene3d?.paint(); }));
  $(".steps").addEventListener("input", (e) => step(+e.target.value));
  $(".prev").addEventListener("click", () => step(S.step - 1));
  $(".next").addEventListener("click", () => step(S.step === D[S.g].steps.length ? 0 : S.step + 1));
  $("#opening").addEventListener("input", (e) => { S.open = S.wish = +e.target.value; playing = false; label(); sliders(); scene3d?.wake(); });
  $("#apart").addEventListener("input", (e) => { S.apart = +e.target.value / 100; sliders(); scene3d?.wake(); });
  const DO = {
    play() { const d = D[S.g]; if (calm) { S.open = S.wish = S.open > d.open.at(-1) / 2 ? d.open[0] : d.open.at(-1); sliders(); } else { playing = !playing; label(); } scene3d?.wake(); },
    in: () => scene3d?.zoom(1 / 1.25), out: () => scene3d?.zoom(1.25), turn: () => scene3d?.turn(180), home: () => scene3d?.home(), clear: () => pick(null),
  };
  $$("[data-do]").forEach((b) => b.addEventListener("click", () => DO[b.dataset.do]()));
  root.addEventListener("keydown", (e) => { if (e.key === "Escape" && S.part != null) pick(null); });

  await show(S.g);
  const go = async () => {
    wait.textContent = "Loading the 3D model";
    try { scene3d = await create(await import("./vendor/three.bundle.js")); await scene3d.show(); wait.textContent = ""; root.classList.add("ready"); }
    catch (e) { console.warn("3D view off:", e.message); scene3d = null; root.classList.add("no3d"); wait.textContent = "No 3D in this browser. Here is a picture of every step."; }
    window.viewer.done = true;
  };
  window.viewer = { state: S, step, show, pick, set(o) { Object.assign(S, o); if ("open" in o) S.wish = o.open; texts(); scene3d?.step(false); }, model: () => scene3d?.model() };           // for tests and stills.mjs
  if (shot) return go();
  const near = new IntersectionObserver((e) => { if (e.some((x) => x.isIntersecting)) { near.disconnect(); go(); } }, { rootMargin: "900px" }); near.observe(root);

  // ---- the scene
  async function create(T) {
    const gl = new T.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: shot }), el = gl.domElement;
    gl.setPixelRatio(Math.min(devicePixelRatio, 2)); gl.toneMapping = T.ACESFilmicToneMapping;
    const scene = new T.Scene(); scene.environment = new T.PMREMGenerator(gl).fromScene(new T.RoomEnvironment(), 0.04).texture;
    const sun = new T.DirectionalLight("#fff", 1.5); scene.add(sun, sun.target);
    const cam = new T.PerspectiveCamera(26, 1, 10, 6000), orbit = new T.OrbitControls(cam, el);
    orbit.enableDamping = !calm; orbit.dampingFactor = 0.12; orbit.enablePan = false; orbit.minDistance = 90; orbit.maxDistance = 2500; orbit.maxPolarAngle = 2.6;
    el.style.touchAction = "pan-y"; el.tabIndex = 0; el.setAttribute("role", "application"); el.setAttribute("aria-label", "3D model. Arrow keys turn it, plus and minus zoom, R resets the view.");
    stage.prepend(el);
    stage.addEventListener("wheel", (e) => { if (!e.ctrlKey && !e.metaKey) e.stopImmediatePropagation(); }, { capture: true }); // the wheel scrolls the page, Ctrl and wheel zoom

    // soft shadow on the ground
    const c = document.createElement("canvas"); c.width = c.height = 256; const x = c.getContext("2d"), rg = x.createRadialGradient(128, 128, 10, 128, 128, 128);
    const floor = new T.Mesh(new T.PlaneGeometry(1, 1), new T.MeshBasicMaterial({ transparent: true, depthWrite: false, toneMapped: false })); floor.rotation.x = -Math.PI / 2; scene.add(floor);
    const dark = matchMedia("(prefers-color-scheme: dark)"), flat = {}, faded = new Map();
    function theme() {
      gl.toneMappingExposure = dark.matches ? 1.05 : 0.92; scene.environmentIntensity = dark.matches ? 0.95 : 0.75;
      const a = dark.matches ? 0.55 : 0.4; x.clearRect(0, 0, 256, 256); const g = x.createRadialGradient(128, 128, 10, 128, 128, 128); g.addColorStop(0, `rgba(0,0,0,${a})`); g.addColorStop(1, "rgba(0,0,0,0)"); x.fillStyle = g; x.fillRect(0, 0, 256, 256);
      floor.material.map?.dispose(); floor.material.map = new T.CanvasTexture(c); floor.material.needsUpdate = true;
      for (const k of ["rail", "link", "same", "new"]) { flat[k] ??= new T.MeshStandardMaterial({ roughness: 0.45, metalness: 0.08 }); flat[k].color.set(color(k === "new" ? "rail" : k)); if (dark.matches) flat[k].color.multiplyScalar(0.72); }
      flat.pick ??= new T.MeshStandardMaterial({ roughness: 0.5, metalness: 0.05, transparent: true });       // transparent only so that it is drawn after the faded parts and stays solid
      for (const m of Object.values(models)) for (const [mat, base] of m.mats) { mat.color.copy(base); if (dark.matches) { const q = { h: 0, s: 0, l: 0 }; base.getHSL(q); if (q.l < 0.05) mat.color.setHSL(q.h, q.s * 0.7, 0.05); } } // very dark plastic would vanish on a dark page
      wake();
    }
    const fade = (m) => { if (!faded.has(m)) { const f = m.clone(); f.transparent = true; f.opacity = 0.1; f.depthWrite = false; faded.set(m, f); } const f = faded.get(m); f.color.copy(m.color); return f; };

    const models = {}, loader = new T.GLTFLoader().setMeshoptDecoder(T.MeshoptDecoder);
    let M = null, shown = { open: S.open, apart: S.apart }, move = null, fly = null, asked = false, near = true, lastPlay = 0, phase = 0;
    const V = (x, y, z) => new T.Vector3(x, y, z), world = ([x, y, z]) => V(x, z, -y);       // CAD: z up, y to the front. Scene: y up. Both in mm
    async function load(g) {
      if (models[g]) return models[g];
      const d = D[g], f = await loader.loadAsync(at(`models/${g}.glb`).href + `?v=${d.version}`), top = f.scene.children[0], m = { d, top, mats: new Map(), items: [], groups: [] };
      top.scale.setScalar(1);                                                                 // the file is in metres for other programs, here mm are handy
      const nodes = []; top.traverse((o) => { if (o.isMesh) nodes[o.userData.i] = o; });
      d.items.forEach(([part, group, step, ...e], i) => { const o = nodes[i]; if (!o) return; if (!m.mats.has(o.material)) m.mats.set(o.material, o.material.color.clone()); m.items.push({ o, part, step, i, mat: o.material, home: o.position.clone(), away: V(...e) }); o.userData.item = m.items.at(-1); m.groups[group] = o.parent; });
      m.groups.forEach((o, k) => { const q = d.groups[k]; if (o) o.userData.path = { ...q, q0: new T.Quaternion(...q.q), axis: q.axis && V(...q.axis) }; });
      top.visible = false; scene.add(top); return (models[g] = m);
    }
    const turnBy = new T.Quaternion();
    function pose(open) {
      const t = ((open - M.d.open[0]) / (M.d.open.at(-1) - M.d.open[0])) * (M.d.open.length - 1);
      for (const o of M.groups) { const p = o?.userData.path; if (!p) continue;
        o.position.set(p.x ? curve(p.x, t) : p.pos[0], p.y ? curve(p.y, t) : p.pos[1], p.z ? curve(p.z, t) : p.pos[2]);
        if (p.sx || p.sy || p.sz) o.scale.set(p.sx ? curve(p.sx, t) : 1, p.sy ? curve(p.sy, t) : 1, p.sz ? curve(p.sz, t) : 1);      // springs
        if (p.deg) o.quaternion.copy(turnBy.setFromAxisAngle(p.axis, (curve(p.deg, t) * Math.PI) / 180)).multiply(p.q0); }
    }
    const shift = V(0, 0, 0), SWING = 34;                                 // degrees the view turns to the side while the parts move out, because they move out to the front and the back
    const ease = (x) => 1 - (1 - x) ** 3;
    function place(now) { // where every part is: home + exploded view + arriving in a build step
      let k = 0; if (move) { const f = Math.min(1, (now - move.at) / 750); k = 1 - ease(f); if (f >= 1) move = null; }
      for (const p of M.items) { p.o.position.copy(p.home).add(shift.copy(p.away).divide(p.o.parent.scale).multiplyScalar(shown.apart)); if (k && p.come && p.step === S.step) p.o.position.addScaledVector(p.come, k); }
      return !!move;
    }
    function paint() {
      if (!M) return;
      const cls = S.mode === "real" ? [] : classes(M.d), sel = S.part;
      for (const p of M.items) {
        const q = M.d.parts[p.part], isNew = S.step && p.step === S.step; p.o.visible = !S.step || p.step <= S.step;
        let m = S.mode === "real" ? (isNew ? flat.new : p.mat) : flat[cls.find((c) => c[2](q))[0]];
        if (sel != null) { if (p.part === sel) { flat.pick.color.set(S.mode === "real" ? "#e8762c" : m.color); m = flat.pick; } else m = fade(p.mat); }
        p.o.material = m; p.o.renderOrder = p.part === sel ? 1 : 0;
      }
      wake();
    }

    // ---- camera
    const box = (k) => { // room for the whole stroke, grown towards the room of the exploded view
      const [lo, hi] = M.d.box, b = new T.Box3().setFromPoints([world(lo), world(hi)]);
      if (k > 0) { if (!M.wide) { M.wide = b.clone(); pose((M.d.open[0] + M.d.open.at(-1)) / 2); for (const p of M.items) p.o.position.copy(p.home).add(shift.copy(p.away).divide(p.o.parent.scale)); M.top.updateMatrixWorld(true); for (const p of M.items) M.wide.expandByObject(p.o); pose(shown.open); place(performance.now()); } b.min.lerp(M.wide.min, k); b.max.lerp(M.wide.max, k); }
      return b;
    };
    function frame(az = VIEW.az, el = VIEW.el, zoom = 1) { // camera place that shows the whole gripper
      const b = box(Math.min(1, Math.max(0, shown.apart))), P = [0, 1, 2, 3, 4, 5, 6, 7].map((i) => V(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z)), t = b.getCenter(V(0, 0, 0)), a = (az * Math.PI) / 180, e = (el * Math.PI) / 180;
      const dir = V(Math.cos(e) * Math.cos(a), Math.sin(e), -Math.cos(e) * Math.sin(a)), side = V(0, 1, 0).cross(dir).normalize(), up = dir.clone().cross(side), h = Math.tan((cam.fov * Math.PI) / 360), w = h * cam.aspect;
      let dist = 0; for (const p of P) { const q = p.clone().sub(t); dist = Math.max(dist, q.dot(dir) + Math.max(Math.abs(q.dot(side)) / w, Math.abs(q.dot(up)) / h)); }
      return { t, p: dir.multiplyScalar(dist * (1.03 - 0.17 * shown.apart) * zoom).add(t) };          // parts moved out never fill the corners of their room
    }
    const angles = () => { const s = new T.Spherical().setFromVector3(cam.position.clone().sub(orbit.target)); return { az: (Math.atan2(-Math.cos(s.theta), Math.sin(s.theta)) * 180) / Math.PI, el: 90 - (s.phi * 180) / Math.PI, r: s.radius }; };
    function goTo(f, now) { if (now || calm) { cam.position.copy(f.p); orbit.target.copy(f.t); fly = null; } else fly = { p: cam.position.clone(), t: orbit.target.clone(), to: f, at: performance.now() }; wake(); }
    const sphere = (p, t) => new T.Spherical().setFromVector3(p.clone().sub(t));
    function flying(now) {
      const k = Math.min(1, (now - fly.at) / 700), e = ease(k), a = sphere(fly.p, fly.t), b = sphere(fly.to.p, fly.to.t); let d = b.theta - a.theta; d = Math.atan2(Math.sin(d), Math.cos(d));
      orbit.target.lerpVectors(fly.t, fly.to.t, e); cam.position.setFromSpherical(new T.Spherical(a.radius + (b.radius - a.radius) * e, a.phi + (b.phi - a.phi) * e, a.theta + d * e)).add(orbit.target);
      if (k >= 1) fly = null; return true;
    }

    // ---- drawing, only when something changes and only on screen
    function wake() { if (!asked && near && !document.hidden) { asked = true; requestAnimationFrame(tick); } }
    function tick(now) {
      asked = false; if (!M) return; let busy = false;
      if (playing) { const d = M.d.open, a = d[0], b = d.at(-1); if (!lastPlay) phase = Math.acos(1 - (2 * (S.open - a)) / (b - a)); phase += lastPlay ? Math.min(60, now - lastPlay) / 1100 : 0; lastPlay = now; S.open = S.wish = shown.open = a + ((b - a) * (1 - Math.cos(phase))) / 2; sliders(); busy = true; } else lastPlay = 0;
      for (const k of ["open", "apart"]) { const d = S[k] - shown[k], end = k === "open" ? 0.05 : 0.001; if (Math.abs(d) < end || calm) shown[k] = S[k]; else { shown[k] += d * 0.22; busy = true; } }
      pose(shown.open); if (place(now)) busy = true;
      if (fly && flying(now)) busy = true;
      const f = frame(VIEW.az - SWING * shown.apart), r = f.p.distanceTo(f.t); // moving the parts out needs more room: keep the zoom of the user, change the distance
      if (!fly && Math.abs(tick.apart - shown.apart) > 1e-4) { const v = cam.position.clone().sub(orbit.target).applyAxisAngle(V(0, 1, 0), (-SWING * (shown.apart - tick.apart) * Math.PI) / 180), old = tick.room || r; orbit.target.copy(f.t); cam.position.copy(f.t).addScaledVector(v, r / old); }
      tick.apart = shown.apart; tick.room = r;
      if (orbit.update()) busy = true;
      sun.target.position.copy(orbit.target); sun.position.copy(cam.position).sub(orbit.target).normalize().add(V(-0.45, 1.1, 0.1)).multiplyScalar(500).add(orbit.target);
      floor.visible = cam.position.y > 1; gl.render(scene, cam); window.viewer.frames = (window.viewer.frames || 0) + 1;
      if (busy) wake();
    }
    tick.apart = 0;
    orbit.addEventListener("start", () => { fly = null; }); orbit.addEventListener("change", wake);
    new IntersectionObserver((e) => { near = e.at(-1).isIntersecting; wake(); }, { rootMargin: "50px" }).observe(stage);
    document.addEventListener("visibilitychange", wake); dark.addEventListener("change", () => { theme(); paint(); });
    new ResizeObserver(() => { const w = el.clientWidth, h = el.clientHeight; if (!w || !h) return; const was = cam.aspect; gl.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); if (M && Math.abs(was - cam.aspect) > 0.01) { const a = angles(); goTo(frame(a.az, a.el), true); } wake(); }).observe(el);
    const zoom = (f) => { fly = null; const v = cam.position.clone().sub(orbit.target); v.setLength(Math.max(orbit.minDistance, Math.min(orbit.maxDistance, v.length() * f))); cam.position.copy(orbit.target).add(v); wake(); };
    const rotate = (az, el) => { const a = angles(), e = Math.max(-55, Math.min(88, a.el + el)), r = cam.position.distanceTo(orbit.target), A = ((a.az + az) * Math.PI) / 180, E = (e * Math.PI) / 180, f = { t: orbit.target.clone(), p: V(Math.cos(E) * Math.cos(A), Math.sin(E), -Math.cos(E) * Math.sin(A)).multiplyScalar(r).add(orbit.target) }; goTo(f, Math.abs(az) < 90); };
    el.addEventListener("keydown", (e) => {
      const k = { ArrowLeft: () => rotate(-10, 0), ArrowRight: () => rotate(10, 0), ArrowUp: () => rotate(0, 8), ArrowDown: () => rotate(0, -8), "+": () => zoom(1 / 1.15), "=": () => zoom(1 / 1.15), "-": () => zoom(1.15), r: home, R: home, Home: home }[e.key];
      if (k && !e.ctrlKey && !e.metaKey && !e.altKey) { e.preventDefault(); k(); }
    });

    // ---- click or tap on a part
    const ray = new T.Raycaster(); let down = null;
    el.addEventListener("pointerdown", (e) => { down = down ? null : [e.clientX, e.clientY, performance.now()]; if (!e.isPrimary) down = null; });
    el.addEventListener("pointercancel", () => { down = null; });
    el.addEventListener("pointerup", (e) => {
      const d = down; down = null; if (!d || Math.hypot(e.clientX - d[0], e.clientY - d[1]) > 6 || performance.now() - d[2] > 600) return;
      const b = el.getBoundingClientRect(); ray.setFromCamera(new T.Vector2(((e.clientX - b.left) / b.width) * 2 - 1, 1 - ((e.clientY - b.top) / b.height) * 2), cam);
      const hit = ray.intersectObjects(M.items.filter((p) => p.o.visible).map((p) => p.o), false)[0]?.object.userData.item; pick(hit && hit.part !== S.part ? hit.part : null);
    });

    function home() { goTo(frame(VIEW.az - SWING * shown.apart)); }
    function look(now) { // a step can name its view. If not, turn only when the new parts are on the side that is hidden now
      const s = M.d.steps[S.step - 1], v = s?.view, a = angles().az, front = Math.sin((a * Math.PI) / 180) > 0;
      if (v) goTo(frame(v[0], v[1], v[2] || 1), now); else if (look.held || (!s && !front) || (s && front === !!s.back)) goTo(frame(s?.back ? VIEW.az - 180 : VIEW.az, VIEW.el), now); look.held = !!v;
    }
    const api = {
      wake, paint, zoom, home, turn: (a) => rotate(a, 0), model: () => M,
      async show() {
        const g = S.g; if (!models[g]) wait.textContent = "Loading the 3D model"; const first = !M, m = await load(g); wait.textContent = ""; if (g !== S.g) return;
        if (M) M.top.visible = false; M = m; M.top.visible = true; const b = M.d.box, w = b[1][0] - b[0][0], h = b[1][1] - b[0][1]; floor.scale.set(w * 1.12, h * 1.7, 1); floor.position.copy(world([(b[0][0] + b[1][0]) / 2, (b[0][1] + b[1][1]) / 2, b[0][2] - 0.5]));
        shown.open = S.open; shown.apart = S.apart; theme(); move = null; tick.room = 0; tick.apart = shown.apart; paint(); const s = M.d.steps[S.step - 1]?.view; goTo(first || !s ? frame(...(s || (first ? [VIEW.az - SWING * shown.apart, VIEW.el] : [angles().az, angles().el]))) : frame(...s), true);
      },
      step(next) {
        const s = M.d.steps[S.step - 1], dir = s?.from && world(s.from).normalize();
        move = null;
        if (next && s && !calm) { pose(S.open); M.top.updateMatrixWorld(true); for (const p of M.items) if (p.step === S.step) { let v = p.away.clone(); if (dir) v = dir.clone().transformDirection(p.o.parent.matrixWorld.clone().invert()); if (v.length() < 1) v = V(0, 0, 1); p.come = v.setLength(65); } move = { at: performance.now() }; }
        look(false); paint();
      },
    };
    return api;
  }
}
