// Opens the finished website in a real browser and does what a reader does. Build first: python dev/site/build.py --check
//   node dev/site/tools/check.mjs              every page at three widths, then the films, the 3D views, the build steps and the charts
//   node dev/site/tools/check.mjs only=index   the same, but only pages with this word in their name. For a second look at one message
//   node dev/site/tools/check.mjs look         the pages against the pictures in dev/site/look, dot by dot
//   node dev/site/tools/check.mjs look --accept     only for a person, in a terminal: these pictures are right from now on
// Needs Node 22 and Edge or Chrome. Every message says what is wrong, where, and what to do about it.
import { existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { createInterface } from "node:readline/promises";
import { fileURLToPath } from "node:url";
import { launch, serve } from "./browser.mjs";

const here = join(dirname(fileURLToPath(import.meta.url)), ".."), out = join(here, "_site"), keep = join(here, "look"), shots = join(here, ".wrangler/look");
if (!existsSync(join(out, "index.html"))) throw new Error("Build the site first: python dev/site/build.py --check");
const docs = readdirSync(join(out, "docs")).filter((f) => f.endsWith(".html")).map((f) => "docs/" + f), PAGES = ["index.html", "build.html", "results.html", "404.html", ...docs];
const only = process.argv.find((a) => a.startsWith("only="))?.slice(5) ?? "", found = new Set(), bad = (where, what, fix) => found.add(`${where}: ${what}\n    ${fix}`), wait = (ms) => new Promise((ok) => setTimeout(ok, ms));
const web = await serve(out), b = await launch();

async function open(page, options, then) {
  if (!page.includes(only)) return;
  const p = await b.page(options), at = `${page} at ${options.width} px`;
  try { await p.go(web.url + page); await wait(300); await then(p, at); }
  catch (e) { // with what the page was doing, because a message that comes only now and then is hard to find again
    const now = await p.run(`[document.readyState, document.hidden ? "hidden" : "visible", "scrolled to " + Math.round(scrollY), ...[...document.querySelectorAll(".x3d, #build")].map((q) => q.className + " at " + Math.round(q.getBoundingClientRect().top)), performance.getEntriesByType("resource").slice(-3).map((q) => q.name.split("/").pop()).join(" ")].join(", ")`).catch(() => "the page no longer answers");
    bad(at, `${e.message.split("\n")[0]} (${now})`, "Open the page in a browser and read its console.");
  }
  for (const line of p.log.filter((l) => /^(ERROR|HTTP|error|warning) /.test(l) && !/GPU stall|GL Driver/.test(l))) bad(at, `the browser says: ${line.slice(0, 200)}`, "Correct the script or the file it names.");
  await p.close();
}
const press = (p, key) => ["keyDown", "keyUp"].reduce((q, type) => q.then(() => p.call("Input.dispatchKeyEvent", { type, key, code: key, windowsVirtualKeyCode: { ArrowRight: 39, ArrowDown: 40, Escape: 27 }[key] })), Promise.resolve());
const point = (p, x, y) => p.call("Input.dispatchMouseEvent", { type: "mouseMoved", x, y });
async function hit(p, selector) { // a real click with the mouse in the middle of the thing, as soon as it stands still and nothing covers it
  const [x, y, free] = await p.run(`(async () => { const e = document.querySelector(${JSON.stringify(selector)}); let old = "", x = 0, y = 0, free = false; const end = performance.now() + 5000;
    do { e.scrollIntoView({ block: "center", behavior: "instant" }); const r = e.getBoundingClientRect(); x = r.x + r.width / 2; y = r.y + r.height / 2; const now = x + " " + y; free = now === old && e.contains(document.elementFromPoint(x, y)); old = now; if (!free) await new Promise((k) => setTimeout(k, 120)); } while (!free && performance.now() < end);
    return [x, y, free]; })()`);
  if (!free) bad(selector, "something covers it, or it never stands still", "A reader could not click it either.");
  for (const type of ["mousePressed", "mouseReleased"]) await p.call("Input.dispatchMouseEvent", { type, x, y, button: "left", clickCount: 1 });
  await wait(250);
}
async function differs(p, one, two) { // share of the dots that are not the same in two pictures
  const url = (d) => `data:image/${d[0] === 0x89 ? "png" : "webp"};base64,${d.toString("base64")}`;
  return p.run(`(async () => { const d = await Promise.all([${JSON.stringify(url(one))}, ${JSON.stringify(url(two))}].map(async (u) => { const i = new Image(); i.src = u; await i.decode(); const c = new OffscreenCanvas(i.width, i.height).getContext("2d"); c.drawImage(i, 0, 0); return c.getImageData(0, 0, i.width, i.height); }));
    if (d[0].width !== d[1].width || d[0].height !== d[1].height) return 1; let n = 0; for (let i = 0; i < d[0].data.length; i += 4) if (Math.max(...[0, 1, 2].map((k) => Math.abs(d[0].data[i + k] - d[1].data[i + k]))) > 40) n++; return n / (d[0].data.length / 4); })()`);
}

async function pages() {
  const todo = PAGES.flatMap((page) => [390, 768, 1280].map((width) => [page, width]));
  const one = (page, width) => open(page, { width, height: 900 }, async (p, at) => {
    const seen = await p.run(`(async () => {
      for (let y = 0; y < document.documentElement.scrollHeight; y += 800) { scrollTo({ top: y, behavior: "instant" }); await new Promise((ok) => setTimeout(ok, 50)); }
      const name = (e) => e.tagName.toLowerCase() + (e.className ? "." + String(e.className).split(" ")[0] : ""), all = [...document.querySelectorAll("body *")];
      return { wide: document.documentElement.scrollWidth <= innerWidth ? [] : all.filter((e) => e.getBoundingClientRect().right > innerWidth + 1 && !e.closest(".scroll, .strip, .tab-list, .stage, pre, table")).slice(0, 3).map(name),
        small: [...document.querySelectorAll("button, .button, input")].filter((e) => e.offsetParent && e.getBoundingClientRect().height < 13).map(name), blind: [...document.images].filter((i) => i.src && i.complete && !i.naturalWidth).map((i) => i.src) };
    })()`);
    if (seen.wide.length) bad(at, `wider than the screen because of ${seen.wide.join(", ")}`, "Let it wrap, or put it into a box with class=\"scroll\".");
    if (seen.small.length) bad(at, `too small to hit: ${seen.small.join(", ")}`, "Make it at least 24 px high.");
    if (seen.blind.length) bad(at, `does not show: ${seen.blind.join(", ")}`, "Make the picture again.");
  });
  await Promise.all([1, 2, 3].map(async () => { for (let job; (job = todo.shift()); ) await one(...job); }));      // three pages at a time
}

async function reader() {
  for (const width of [1920, 2560]) await open("index.html", { width, height: 900 }, async (p, at) => {
    if (!(await p.run(`document.querySelector(".strip video:last-child").getBoundingClientRect().right >= document.documentElement.clientWidth - 1`))) bad(at, "the row of clips ends before the edge of the screen", "The clips have to grow: flex in .strip video, css/site.css.");
  });
  for (const width of [390, 1280]) await open("index.html", { width, height: 900 }, async (p, at) => {
    const plays = () => p.run(`[...document.querySelectorAll(".strip video")].filter((v) => !v.paused).length`);
    await wait(1500); if (!(await plays())) bad(at, "no film in the row plays", "See js/page.js, \"A film plays while it is on the screen\".");
    await hit(p, ".strip-stop"); if (await plays()) bad(at, "the Pause button does not stop the films", "See js/page.js, \"The row of clips\".");
    await p.run(`document.querySelector("#exploded").scrollIntoView({ behavior: "instant" })`); await p.until(`document.querySelector(".x3d.is-live")`, 90000);
    const box = () => p.run(`(() => { const r = document.querySelector("#exploded .stage").getBoundingClientRect(); return { x: r.x, y: r.y + scrollY, width: r.width, height: r.height, scale: 1 }; })()`);
    const set = (v) => p.run(`(() => { const i = document.querySelector("#exploded input"); i.value = ${v}; i.dispatchEvent(new Event("input")); })()`);
    await set(0); await wait(900); const one = await p.shot({ clip: await box() }); await set(100); await wait(1200); const two = await p.shot({ clip: await box() });
    if ((await differs(p, one, two)) < 0.03) bad(at, "the slider does not take the hand apart", "See js/exploded.js, slider.");
    await p.run(`(() => { document.querySelector("#exploded details").open = true; })()`); await hit(p, ".x3d-list button"); if (await p.run(`document.querySelector(".x3d-card").hidden`)) bad(at, "a part in the list opens no card", "See js/exploded.js, choose().");
    await hit(p, "#exploded .tab-list button:nth-child(2)"); await wait(1500); if (!(await p.run(`document.querySelector("#exploded summary").textContent.includes("Rail")`))) bad(at, "the tab OLGA Rail does not show the other hand", "See js/exploded.js, show().");
  });
  // names in the 3D view that lie on each other, or that the line of another name runs through
  const CROSSED = `(() => { const o = document.querySelector(".x3d-names").getBoundingClientRect(), S = [...document.querySelectorAll(".x3d-names span")], R = S.map((s) => s.getBoundingClientRect()), name = (i) => "'" + S[i].textContent + "'", out = [];
    document.querySelectorAll(".x3d-lines path").forEach((e, k) => { const [a, b, c, d] = e.getAttribute("d").match(/-?[0-9.]+/g).map(Number); R.forEach((r, j) => { for (let t = 0; j !== k && t <= 1; t += 0.02) { const x = o.x + a + (c - a) * t, y = o.y + b + (d - b) * t; if (x > r.left + 1 && x < r.right - 1 && y > r.top + 4 && y < r.bottom - 4) { out.push("the line of " + name(k) + " runs through " + name(j)); break; } } }); });
    R.forEach((a, i) => R.forEach((b, j) => { if (j > i && a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 4 && b.top < a.bottom - 4) out.push(name(i) + " lies on " + name(j)); })); return out; })()`;
  for (const width of [390, 768, 1280]) await open("index.html", { width, height: 900 }, async (p, at) => {
    await p.run(`document.querySelector("#exploded").scrollIntoView({ behavior: "instant" })`); await p.until(`document.querySelector(".x3d.is-live")`, 90000);
    for (const n of [1, 2, 3]) {
      await hit(p, `#exploded .tab-list button:nth-child(${n})`); await wait(1500); await p.run(`(() => { const i = document.querySelector("#exploded input"); i.value = 100; i.dispatchEvent(new Event("input")); })()`); await wait(1000);
      for (const q of await p.run(CROSSED)) bad(at, `3D view, hand ${n}: ${q}`, "Give one of them another place in NAMES, js/exploded.js.");
    }
  });
  for (const width of [390, 1280]) await open("build.html", { width, height: 900 }, async (p, at) => {
    const title = () => p.run(`document.querySelector(".b3d-panel h2").textContent`), steps = await p.run(`document.querySelectorAll(".b3d-dots button").length`);
    await p.until(`document.querySelector("#build.is-live")`, 90000); await hit(p, ".b3d-dots li:nth-child(3) button"); const third = await title(); if (!(await p.run(`document.querySelector(".b3d-panel p").textContent.startsWith("Step 3 of ${steps}")`))) bad(at, "the button 3 does not open step 3", "See js/viewer.js, go().");
    await hit(p, ".b3d-go .button"); if ((await title()) === third) bad(at, "\"Done, next step\" does not lead to the next step", "See js/viewer.js, write()."); if (!(await p.run(`document.querySelector(".b3d-dots li:nth-child(3) button").classList.contains("is-done")`))) bad(at, "a finished step has no tick", "See js/viewer.js, write().");
    await p.go(web.url + "build.html"); await wait(600); if (!(await p.run(`document.querySelector(".b3d-dots li:nth-child(3) button").classList.contains("is-done")`))) bad(at, "the ticks are gone after a reload", "See keep() in js/viewer.js.");
    for (const hand of ["rail", "iris"]) { await hit(p, `button[data-hand=${hand}]`); await wait(500); if (!(await p.run(`document.querySelector(".panel[data-hand=link]").hidden && !document.querySelector(".panel[data-hand=${hand}]").hidden`))) bad(at, `the tab of ${hand} does not show its own table`, "See js/viewer.js, write()."); } await p.run("localStorage.clear()");
  });
  await open("results.html", { width: 1280, height: 900 }, async (p, at) => {
    await p.until(`document.querySelectorAll(".chart").length`, 20000); const wanted = await p.run(`[...document.querySelectorAll("[data-charts]")].reduce((n, e) => n + e.dataset.charts.split(",").length, 0)`), there = await p.run(`document.querySelectorAll(".chart").length`); if (there !== wanted) bad(at, `${there} of ${wanted} charts are drawn`, "Run python dev/tools/results.py, or correct data-charts.");
    const before = await p.run(`document.querySelector(".chart .say").textContent`); await hit(p, ".chart .tab-list button:nth-child(2)"); if ((await p.run(`document.querySelector(".chart .say").textContent`)) === before) bad(at, "a tab does not change its chart", "See js/results.js, pick().");
    await p.run(`document.querySelector(".rows li").focus()`); await press(p, "ArrowDown"); if (!(await p.run(`document.activeElement === document.querySelectorAll(".rows li")[1] && !document.querySelector(".tip").hidden`))) bad(at, "the arrow keys do not move through a chart", "See js/results.js, rowList().");
    const line = await p.run(`(() => { const e = document.querySelector(".lines"); e.scrollIntoView({ block: "center", behavior: "instant" }); const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; })()`); await point(p, ...line); await wait(200); if (!(await p.run(`[...document.querySelectorAll(".lines")].some((e) => !e.parentElement.querySelector(".tip").hidden)`))) bad(at, "pointing at a line shows no values", "See js/results.js, lines().");
  });
  await open("docs.html?page=safety", { width: 390, height: 900 }, async (p, at) => { await p.until(`location.pathname.endsWith("/docs/safety.html")`, 5000).catch(() => bad(at, "an old address does not lead to the document", "See js/docs.js.")); if (await p.run(`document.querySelector(".docs-menu").open`)) bad(at, "the list of all documents is open on a phone", "See js/docs.js, fold()."); });
}

async function look() {
  const accept = process.argv.includes("--accept"); mkdirSync(keep, { recursive: true }); mkdirSync(shots, { recursive: true });
  if (accept) {
    if (!process.stdin.isTTY) throw new Error("Only a person can accept a new look, in a terminal of their own.");
    const ask = createInterface({ input: process.stdin, output: process.stdout }), said = await ask.question("Did you look at the pictures in dev/site/.wrangler/look, and are they right? Type yes: "); ask.close(); if (said !== "yes") return console.log("Nothing changed.");
  }
  for (const page of ["index.html", "build.html", "results.html", "404.html", "docs/start.html", "docs/build-link.html"]) for (const width of [390, 1280]) await open(page, { width, height: 1500, calm: true }, async (p) => {
    await wait(1200); const name = `${page.replace(/\W/g, "_").replace("_html", "")}_${width}.webp`, now = await p.shot({ format: "webp", quality: 80, clip: { x: 0, y: 0, width, height: 1500, scale: 0.5 } }), old = join(keep, name); writeFileSync(join(shots, name), now);
    if (accept || !existsSync(old)) { writeFileSync(old, now); return console.log(`dev/site/look/${name} is new`); }
    const share = await differs(p, readFileSync(old), now); if (share > 0.004) bad(name, `${(100 * share).toFixed(1)} % of it looks different`, `Compare it with dev/site/.wrangler/look/${name}. If you did not mean it, correct the page. If you did, a person runs: node dev/site/tools/check.mjs look --accept`);
  });
}

try { if (process.argv.includes("look")) await look(); else { await pages(); console.log(`${PAGES.length} pages at three widths`); await reader(); console.log("films, 3D views, build steps, charts, old addresses"); } }
finally { await b.close(); web.close(); }
console.log(found.size ? [...found].join("\n") + `\n${found.size} to correct` : "Everything works."); process.exitCode = +!!found.size;
