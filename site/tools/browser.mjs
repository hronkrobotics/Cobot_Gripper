// Drives a headless Edge or Chrome that is already on the computer. No packages needed (Node 22 or newer).
// serve(root) starts a small local web server, launch() a browser. gpu: true uses the graphics card if there is one (faster, and without the tiny bright dots of software drawing). Used by stills.mjs and for test pictures.
import { spawn } from "node:child_process";
import { createServer } from "node:http";
import { existsSync, mkdtempSync, rmSync } from "node:fs";
import { readFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { extname, join, normalize, sep } from "node:path";

const TYPES = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css", ".json": "application/json", ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".glb": "model/gltf-binary", ".woff2": "font/woff2" };
export function serve(root, port = 0) {
  return new Promise((ok) => {
    const s = createServer(async (q, r) => {
      const p = normalize(join(root, decodeURIComponent(new URL(q.url, "http://x").pathname)));
      if (!p.startsWith(normalize(root).replace(/[\\/]$/, "") )) return r.writeHead(403).end();
      try {
        const f = p.endsWith(sep) ? join(p, "index.html") : p;
        const b = await readFile(f);
        r.writeHead(200, { "content-type": TYPES[extname(f).toLowerCase()] || "application/octet-stream", "cache-control": "no-store" }).end(b);
      } catch { r.writeHead(404).end("not found"); }
    });
    s.listen(port, "127.0.0.1", () => ok({ url: `http://127.0.0.1:${s.address().port}/`, close: () => s.close() }));
  });
}

const PLACES = [process.env.BROWSER_EXE, "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe", "C:/Program Files/Google/Chrome/Application/chrome.exe",
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/microsoft-edge"];
export async function launch({ webgl = true, gpu = false } = {}) {
  const exe = PLACES.find((p) => p && existsSync(p));
  if (!exe) throw new Error("No Edge or Chrome found. Set BROWSER_EXE to the program file.");
  const dir = mkdtempSync(join(tmpdir(), "gripper-site-"));
  const child = spawn(exe, ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${dir}`, "--no-first-run", "--hide-scrollbars", "--mute-audio",
    ...(webgl ? [...(gpu ? [] : ["--use-angle=swiftshader"]), "--enable-unsafe-swiftshader"] : ["--disable-gpu", "--disable-3d-apis"]), "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
  const ws = await new Promise((ok, no) => {
    let t = ""; const late = setTimeout(() => no(new Error("browser did not start")), 30000);
    child.stderr.on("data", (d) => { t += d; const m = /ws:\/\/\S+/.exec(t); if (m) { clearTimeout(late); ok(m[0]); } });
  });
  const sock = new WebSocket(ws); await new Promise((ok) => (sock.onopen = ok));
  let id = 0; const wait = new Map(), hear = new Map();
  sock.onmessage = (e) => {
    const m = JSON.parse(e.data);
    if (m.id) { const w = wait.get(m.id); wait.delete(m.id); m.error ? w.no(new Error(m.error.message)) : w.ok(m.result); }
    else hear.get(m.sessionId)?.(m.method, m.params);
  };
  const call = (method, params = {}, sessionId) => new Promise((ok, no) => { wait.set(++id, { ok, no }); sock.send(JSON.stringify({ id, method, params, sessionId })); });
  return {
    async page({ width = 1440, height = 900, scale = 1, dark = false, mobile = false, calm = false, clear = false, print = false } = {}) {
      const { targetId } = await call("Target.createTarget", { url: "about:blank" });
      const { sessionId } = await call("Target.attachToTarget", { targetId, flatten: true });
      const c = (m, p) => call(m, p, sessionId), log = [];
      hear.set(sessionId, (m, p) => {
        if (m === "Runtime.exceptionThrown") log.push("ERROR " + (p.exceptionDetails.exception?.description || p.exceptionDetails.text));
        if (m === "Runtime.consoleAPICalled" && p.type !== "debug") log.push(p.type + " " + p.args.map((a) => a.value ?? a.description).join(" "));
        if (m === "Network.responseReceived" && p.response.status >= 400) log.push(`HTTP ${p.response.status} ${p.response.url}`);
      });
      await c("Page.enable"); await c("Runtime.enable"); await c("Network.enable");
      await c("Emulation.setDeviceMetricsOverride", { width, height, deviceScaleFactor: scale, mobile });
      if (mobile) await c("Emulation.setTouchEmulationEnabled", { enabled: true, maxTouchPoints: 5 });
      await c("Emulation.setEmulatedMedia", { media: print ? "print" : "", features: [{ name: "prefers-color-scheme", value: dark ? "dark" : "light" }, { name: "prefers-reduced-motion", value: calm ? "reduce" : "no-preference" }] });
      if (clear) await c("Emulation.setDefaultBackgroundColorOverride", { color: { r: 0, g: 0, b: 0, a: 0 } });
      const run = async (js) => {
        const r = await c("Runtime.evaluate", { expression: js, awaitPromise: true, returnByValue: true });
        if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
        return r.result.value;
      };
      const until = async (js, ms = 30000) => { const end = Date.now() + ms; while (!(await run(`!!(${js})`).catch(() => false))) { if (Date.now() > end) throw new Error("waited too long for " + js); await new Promise((q) => setTimeout(q, 100)); } };
      return {
        log, run, until, call: c,
        async go(url) { await c("Page.navigate", { url }); await until("document.readyState==='complete' && location.href!=='about:blank'"); },
        async shot({ format = "png", quality, full = false, clip } = {}) {
          if (full) { const { cssContentSize: z } = await c("Page.getLayoutMetrics"); clip = { x: 0, y: 0, width: z.width, height: z.height, scale: 1 }; }
          const { data } = await c("Page.captureScreenshot", { format, quality, clip, captureBeyondViewport: !!clip });
          return Buffer.from(data, "base64");
        },
        close: () => call("Target.closeTarget", { targetId }),
      };
    },
    async close() {
      try { await call("Browser.close"); } catch {}
      await new Promise((ok) => { child.once("exit", ok); setTimeout(ok, 3000); });
      try { rmSync(dir, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch {}
    },
  };
}
