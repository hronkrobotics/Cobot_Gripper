// Takes the still pictures from the 3D model of the page: site/img/still_<id>.webp and one for every build step.
// They are the hero pictures and stand in for the 3D view where a browser has no WebGL.
//   node site/tools/stills.mjs [link] [rail]      needs Node 22 and Edge or Chrome
import { readFileSync, writeFileSync, readdirSync, unlinkSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { launch, serve } from "./browser.mjs";
const root = join(dirname(fileURLToPath(import.meta.url)), "../.."), img = join(root, "site/img");
const which = process.argv.slice(2).length ? process.argv.slice(2) : ["link", "rail"];
const web = await serve(root), b = await launch({ gpu: true });
try {
  for (const g of which) {
    const n = JSON.parse(readFileSync(join(root, `site/data/${g}.json`))).steps.length;
    for (const f of readdirSync(img)) if (f.startsWith(`still_${g}_`)) unlinkSync(join(img, f));
    const p = await b.page({ width: 900, height: 900, clear: true });
    await p.go(`${web.url}index.html?shot&g=${g}&open=70`); await p.until("window.viewer?.done", 60000);
    const save = async (name, quality) => { await p.run("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>setTimeout(r,150))))"); const d = await p.shot({ format: "webp", quality }); if (d.length < 3000) throw new Error(name + " came out empty"); writeFileSync(join(img, name), d); return d.length; };
    let sum = await save(`still_${g}.webp`, 88);
    { const q = await b.page({ width: 900, height: 900, clear: true, dark: true }); await q.go(`${web.url}index.html?shot&g=${g}&open=70`); await q.until("window.viewer?.done", 60000); await new Promise((r) => setTimeout(r, 400)); const d = await q.shot({ format: "webp", quality: 88 }); writeFileSync(join(img, `still_${g}_dark.webp`), d); sum += d.length; await q.close(); }
    for (let s = 1; s <= n; s++) { await p.run(`viewer.set({step:${s}})`); sum += await save(`still_${g}_${String(s).padStart(2, "0")}.webp`, 70); }
    console.log(`${g}: ${n + 2} pictures, ${Math.round(sum / 1000)} kB`, p.log.filter((l) => !l.includes("/site/img/still_")).join("\n")); await p.close();
  }
} finally { await b.close(); web.close(); }
