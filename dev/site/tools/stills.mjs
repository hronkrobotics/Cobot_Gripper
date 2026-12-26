// Takes the pictures that stand in for the 3D view where a browser has no WebGL: dev/site/img/exploded_<hand>.webp and exploded_<hand>_dark.webp.
// Run it after export_site_data.py:   node dev/site/tools/stills.mjs [link] [rail]      needs Node 22 and Edge or Chrome
import { writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { launch, serve } from "./browser.mjs";

const site = join(dirname(fileURLToPath(import.meta.url)), ".."), hands = process.argv.slice(2).length ? process.argv.slice(2) : ["link", "rail"];
const web = await serve(site), b = await launch({ gpu: true });
try {
  for (const dark of [false, true]) {
    const p = await b.page({ width: 1160, height: 900, scale: 1.4, dark, calm: true, clear: true });
    await p.go(web.url + "404.html");
    await p.run(`(async () => {
      document.head.insertAdjacentHTML("beforeend", "<style>html,body{background:none!important}.x3d-stage{height:760px!important;border:0!important;background:none!important}</style>");
      document.body.innerHTML = "<div id=x></div>";
      const { mountExploded } = await import("/js/exploded.js"); window.api = await mountExploded("#x", {}); await api.ready;
    })()`);
    await p.until("document.querySelector('.x3d.is-live')", 60000);
    for (const hand of hands) {
      await p.run(`(async () => { await api.show("${hand}"); api.set({ k: 1 }); await new Promise((r) => setTimeout(r, 900)); })()`);
      const box = await p.run("(() => { const r = document.querySelector('.x3d-stage').getBoundingClientRect(); return { x: r.x, y: r.y + scrollY, width: r.width, height: r.height, scale: 1 }; })()");
      const d = await p.shot({ format: "webp", quality: 82, clip: box }), name = `exploded_${hand}${dark ? "_dark" : ""}.webp`;
      if (d.length < 20000) throw new Error(name + " came out empty");
      writeFileSync(join(site, "img", name), d); console.log(name, Math.round(d.length / 1000), "kB");
    }
    const bad = p.log.filter((l) => !l.includes("exploded_")); if (bad.length) console.log(bad.join("\n"));
    await p.close();
  }
} finally { await b.close(); web.close(); }
