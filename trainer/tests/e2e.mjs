// End-to-end check of the trainer in headless Chromium.
//   node tests/e2e.mjs [--shots DIR] [pid ...]
// Needs puppeteer-core and a Chromium (CHROME env var or @sparticuz/chromium). Run build/build.py first.
// For every problem it: opens it, runs the empty stub (must run and fail some tests),
// loads the reference answer into the editor and runs it (must pass every test),
// steps through every visualization frame (no script errors allowed), and opens the
// lesson, primer, hints and solution views.
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";

const require = createRequire(process.env.NODE_MODULES ? path.join(process.env.NODE_MODULES, "x.js") : import.meta.url);
const puppeteer = require("puppeteer-core");
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const APP = path.join(ROOT, "app");
const args = process.argv.slice(2);
const shotsAt = args.indexOf("--shots");
const SHOTS = shotsAt >= 0 ? args.splice(shotsAt, 2)[1] : null;
const only = args;

const TYPES = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".json": "application/json", ".wasm": "application/wasm" };
const server = http.createServer((req, res) => {
  const rel = decodeURIComponent(req.url.split("?")[0]).replace(/^\/+/, "") || "index.html";
  const f = path.join(APP, rel);
  if (!f.startsWith(APP) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "Content-Type": TYPES[path.extname(f)] || "application/octet-stream" });
  fs.createReadStream(f).pipe(res);
});
await new Promise(r => server.listen(0, "127.0.0.1", r));
const url = `http://127.0.0.1:${server.address().port}/`;

let exe = process.env.CHROME, launchArgs = [];
if (!exe) { const chromium = require("@sparticuz/chromium").default || require("@sparticuz/chromium"); exe = await chromium.executablePath(); launchArgs = chromium.args; }
const browser = await puppeteer.launch({ executablePath: exe, args: launchArgs, headless: true, defaultViewport: { width: 1440, height: 900 } });
const page = await browser.newPage();
const errors = [];
page.on("pageerror", e => errors.push(String(e)));
page.on("console", m => { if (m.type() === "error" && !/fonts\.googleapis|ERR_|Failed to load resource/.test(m.text())) errors.push(m.text()); });
await page.goto(url, { waitUntil: "load" });
await page.waitForFunction(() => window.__ic && window.__ic.order.length > 0, { timeout: 30000 });
await page.waitForFunction(() => /Run/.test(document.getElementById("run").textContent), { timeout: 120000 });
// dismiss the welcome box
await page.evaluate(() => { const w = document.getElementById("welcome"); if (!w.hidden) document.getElementById("wgo").click(); });

const pids = (await page.evaluate(() => window.__ic.order)).filter(p => !only.length || only.includes(p));
const fails = [];
let frames = 0;
const runNow = async () => {
  await page.evaluate(() => window.__ic.go());
  await page.waitForFunction(() => !/Stop|Running/.test(document.getElementById("run").textContent + document.getElementById("olab").textContent), { timeout: 60000 });
  return page.evaluate(() => { const m = [...document.getElementById("out").textContent.matchAll(/^Passed (\d+)\/(\d+)\s*$/gm)].pop(); return m ? [+m[1], +m[2], document.getElementById("out").textContent] : [null, null, document.getElementById("out").textContent]; });
};
for (const pid of pids) {
  const info = await page.evaluate(pid => { window.__ic.open(pid, { keepStudy: false }); window.__ic.closeStudy(); const p = window.__ic.catalog.get(pid); return { path: p.path, stub: p.stub }; }, pid);
  // 1. the empty stub
  await page.evaluate(stub => document.querySelector(".CodeMirror").CodeMirror.setValue(stub), info.stub);
  let [ps, ts, txt] = await runNow();
  if (ps === null || ps === ts) fails.push(`${pid}: stub run gave ${ps}/${ts}\n${txt.slice(-400)}`);
  // 2. the reference answer
  const answer = fs.readFileSync(path.join(ROOT, "practice", "answers", info.path), "utf8");
  await page.evaluate(a => document.querySelector(".CodeMirror").CodeMirror.setValue(a), answer);
  [ps, ts, txt] = await runNow();
  if (ps === null || ps !== ts) fails.push(`${pid}: answer run gave ${ps}/${ts}\n${txt.slice(-600)}`);
  if (SHOTS && pid === pids[0]) await page.screenshot({ path: path.join(SHOTS, `${pid}-editor.png`) });
  // 3. lesson, primer, solution views
  for (const mode of ["teach", "primer", "sol"]) {
    await page.evaluate(m => window.__ic.openStudy(m), mode);
    const len = await page.evaluate(() => document.getElementById("sbody").innerText.length);
    if (len < 200) fails.push(`${pid}: ${mode} view looks empty (${len} chars)`);
    if (SHOTS && mode === "teach") await page.screenshot({ path: path.join(SHOTS, `${pid}-teach.png`) });
  }
  // 4. every visualization frame of every scenario
  await page.evaluate(() => window.__ic.openStudy("watch"));
  const nsc = await page.evaluate(() => { const s = document.querySelector(".vz-sc"); return s ? s.options.length : 1; });
  for (let si = 0; si < nsc; si++) {
    await page.evaluate(si => { const s = document.querySelector(".vz-sc"); if (s) { s.value = String(si); s.dispatchEvent(new Event("change")); } }, si);
    const n = await page.evaluate(() => +document.querySelector(".vz-slider").max + 1);
    for (let fi = 0; fi < n; fi++) {
      const ok = await page.evaluate(() => { const st = document.querySelector(".vz-stage"); return st && st.children.length > 0 && !/undefined|NaN|\[object Object\]/.test(st.innerHTML); });
      if (!ok) fails.push(`${pid}: scenario ${si} frame ${fi} rendered badly`);
      if (SHOTS && (fi === Math.floor(n / 2))) await page.screenshot({ path: path.join(SHOTS, `${pid}-watch-${si}.png`) });
      frames++;
      await page.evaluate(() => document.querySelector('.vz-ctl [data-a="next"]').click());
    }
  }
  await page.evaluate(() => window.__ic.closeStudy());
  console.log(`ok  ${pid}`);
}
if (errors.length) fails.push("page errors:\n" + [...new Set(errors)].join("\n"));
await browser.close(); server.close();
console.log(`${pids.length} problems, ${frames} frames stepped`);
if (fails.length) { console.log("FAILURES:\n" + fails.join("\n\n")); process.exit(1); }
console.log("all e2e checks passed");
