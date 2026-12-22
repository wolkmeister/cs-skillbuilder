/* Interview Cake Trainer. Built on the same pieces as CS Skillbuilder (Pyodide in a
   worker, CodeMirror 5, course/*.json modules), so its modules can be dropped into that
   app later. Everything the learner does is kept in localStorage under "ictrainer-*". */
(function () {
"use strict";
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const pad = n => String(n).padStart(2, "0");
const stamp = ms => { const d = new Date(ms); return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`; };
const hm = ms => { const d = new Date(ms); return `${pad(d.getMonth() + 1)}/${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`; };
const store = (k, v) => { try { localStorage.setItem("ictrainer-" + k, JSON.stringify(v)); } catch (e) {} };
const load = (k, d) => { try { const v = JSON.parse(localStorage.getItem("ictrainer-" + k) || "null"); return v ?? d; } catch (e) { return d; } };
const say = (t, bad) => { $("msg").textContent = t; $("msg").className = bad ? "bad" : ""; $("msg").style.padding = t ? "8px 14px" : "0 14px"; clearTimeout(say.t); if (t) say.t = setTimeout(() => say(""), bad ? 15000 : 7000); };

// ---------------------------------------------------------------- markdown
function inline(s) {
  return String(s).split("`").map((part, k) => k % 2 ? `<code>${esc(part)}</code>` :
    esc(part).replace(/\*\*(.+?)\*\*/g, "<b>$1</b>").replace(/(^|[\s(])\*([^*\s][^*]*?)\*(?=[\s.,;:!?)]|$)/g, "$1<i>$2</i>")
      .replace(/\[([^\]]+)\]\((https:\/\/[^)\s]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>')).join("");
}
const indentOf = l => l.match(/^ */)[0].length;
const LIST = /^(\s*)([-*]|\d+\.)\s+(.*)$/;
function blocks(L) {
  let h = "", i = 0, para = [];
  const flush = () => { if (para.length) { h += `<p>${inline(para.join(" "))}</p>`; para = []; } };
  while (i < L.length) {
    const l = L[i];
    let m;
    if (/^```/.test(l.trim())) {
      flush(); const lang = l.trim().slice(3).trim(), base = indentOf(l), buf = []; i++;
      while (i < L.length && !/^```/.test(L[i].trim())) buf.push(L[i++].slice(base)); i++;
      h += `<pre data-lang="${esc(lang)}"><code>${esc(buf.join("\n"))}</code></pre>`; continue;
    }
    if (l.trim() === "[[watch]]") { flush(); h += `<p><button class="run watchbtn" data-go="watch">▶ Watch it run</button></p>`; i++; continue; }
    if ((m = l.match(/^(#{1,4})\s+(.*)/))) { flush(); const n = Math.min(3, m[1].length); h += `<h${n}>${inline(m[2])}</h${n}>`; i++; continue; }
    if (/^\s*\|/.test(l) && i + 1 < L.length && /^\s*\|?\s*:?-{2,}/.test(L[i + 1])) {
      flush(); const cells = r => r.trim().replace(/^\||\|$/g, "").split("|").map(c => c.trim());
      const head = cells(l); i += 2; let rows = "";
      while (i < L.length && /^\s*\|/.test(L[i])) { rows += `<tr>${cells(L[i]).map(c => `<td>${inline(c)}</td>`).join("")}</tr>`; i++; }
      h += `<table><thead><tr>${head.map(c => `<th>${inline(c)}</th>`).join("")}</tr></thead><tbody>${rows}</tbody></table>`; continue;
    }
    if ((m = l.match(LIST))) {
      flush();
      const ind = m[1].length, ord = /\d/.test(m[2]);
      let items = "";
      while (i < L.length) {
        const mm = L[i].match(LIST);
        if (!mm || mm[1].length !== ind || /\d/.test(mm[2]) !== ord) break;
        const inner = ind + mm[2].length + 1, body = [mm[3]];
        i++;
        while (i < L.length) {
          const t = L[i];
          if (t.trim() === "") { if (i + 1 < L.length && L[i + 1].trim() && indentOf(L[i + 1]) > ind) { body.push(""); i++; continue; } break; }
          if (indentOf(t) > ind) { body.push(t.slice(Math.min(indentOf(t), inner))); i++; continue; }
          if (!LIST.test(t) && !/^(#|```|>|\|)/.test(t.trim()) && body.length === 1 && t.trim()) { body[0] += " " + t.trim(); i++; continue; }
          break;
        }
        const rest = body.slice(1);
        const restHtml = rest.some(x => x.trim()) ? blocks(rest) : "";
        items += `<li>${inline(body[0])}${restHtml}</li>`;
      }
      h += ord ? `<ol>${items}</ol>` : `<ul>${items}</ul>`; continue;
    }
    if (/^>\s?/.test(l)) { flush(); const buf = []; while (i < L.length && /^>\s?/.test(L[i])) buf.push(L[i++].replace(/^>\s?/, "")); h += `<blockquote>${inline(buf.join(" "))}</blockquote>`; continue; }
    if (!l.trim()) { flush(); i++; continue; }
    para.push(l.trim()); i++;
  }
  flush();
  return h;
}
const md = src => blocks(String(src).replace(/\r/g, "").split("\n"));
function highlight(root) {
  root.querySelectorAll("pre[data-lang]").forEach(pre => {
    const lang = pre.dataset.lang, code = pre.textContent;
    if (window.CodeMirror && CodeMirror.runMode && /^(python|py|)$/.test(lang)) { pre.classList.add("cm-s-default"); pre.textContent = ""; CodeMirror.runMode(code, "python", pre); }
  });
}

// ---------------------------------------------------------------- state
let course = { tracks: [], modules: [] };
const catalog = new Map(), modById = new Map(); let order = [];
let curPid = load("cur", null);
let stat = load("stat", {});           // pid -> {read, watched, hints, sol, runs, solved, solvedAt, last}
let log = load("log", {});             // pid -> [{at, kind, text, tests, ok, code}]
const meta = pid => catalog.get(pid);
const codeKey = pid => "code-" + pid;
const S = pid => (stat[pid] = stat[pid] || { hints: 0, runs: 0 });
const saveStat = () => store("stat", stat);
function addLog(pid, e) { (log[pid] = log[pid] || []).push({ at: Date.now(), ...e }); if (log[pid].length > 300) log[pid].splice(0, log[pid].length - 300); store("log", log); drawHist(); }
function statusOf(pid) {
  const s = stat[pid]; if (!s) return "";
  if (s.solved) return "solved";
  if (s.runs) return "wip";
  if (s.read || s.watched) return "read";
  return "";
}

// ---------------------------------------------------------------- editor
const cm = CodeMirror($("ed"), {
  value: "", mode: "python", lineNumbers: true, indentUnit: 4, tabSize: 4, indentWithTabs: false,
  matchBrackets: true, styleActiveLine: true, autofocus: true, lineWrapping: true,
  extraKeys: {
    Tab: c => { if (c.somethingSelected()) c.indentSelection("add"); else { const col = c.getCursor().ch; c.replaceSelection(" ".repeat(4 - col % 4)); } },
    "Shift-Tab": c => c.indentSelection("subtract"),
    Backspace: c => {
      if (c.somethingSelected()) return CodeMirror.Pass;
      const cur = c.getCursor(), before = c.getLine(cur.line).slice(0, cur.ch);
      if (cur.ch > 0 && /^ +$/.test(before)) { const n = ((cur.ch - 1) % 4) + 1; c.replaceRange("", { line: cur.line, ch: cur.ch - n }, cur); return; }
      return CodeMirror.Pass;
    },
  },
});
// Typing the ":" of else/elif/except/finally snaps the line back to its matching block
cm.on("inputRead", (c, ch) => {
  if (ch.text.join("") !== ":") return;
  const ln = c.getCursor().line, txt = c.getLine(ln);
  if (!/^\s*(else|elif\b.*|except\b.*|finally)\s*:\s*$/.test(txt)) return;
  const cur = txt.match(/^ */)[0].length, isExc = /^\s*(except|finally)/.test(txt);
  const opener = isExc ? /^\s*(try|except\b.*)\s*:/ : /^\s*(if|elif|for|while|else)\b.*:/;
  for (let i = ln - 1; i >= 0; i--) {
    const t = c.getLine(i); if (!t.trim()) continue;
    const ind = t.match(/^ */)[0].length;
    if (ind <= cur && opener.test(t)) { if (ind !== cur) { const pos = c.getCursor(); c.replaceRange(" ".repeat(ind), { line: ln, ch: 0 }, { line: ln, ch: cur }); c.setCursor({ line: ln, ch: pos.ch - (cur - ind) }); } return; }
    if (ind < cur && ind === 0) return;
  }
});
cm.on("renderLine", (c, line, elt) => {
  const ws = (line.text.match(/^ */) || [""])[0].length, off = ws * c.defaultCharWidth();
  elt.style.textIndent = "-" + off + "px"; elt.style.paddingLeft = (4 + off) + "px";
});
cm.addOverlay({ token(stream) {
  if (stream.sol() || stream.string.slice(0, stream.pos).trim() === "") {
    if (stream.match("    ")) return "indent-guide";
    if (stream.match(/^ {1,3}(?=\S)/)) return null;
  }
  stream.skipToEnd(); return null;
} });
let saveT = null;
cm.on("change", () => { clearTimeout(saveT); saveT = setTimeout(() => { if (curPid) store(codeKey(curPid), cm.getValue()); }, 400); });

// ---------------------------------------------------------------- Python runner (same worker as CS Skillbuilder)
const RUN = { ready: false, starting: false, w: null, busy: null, seq: 0, mode: "worker" };
const out = $("out"), run = $("run");
const add = (t, c) => { const s = document.createElement("span"); if (c) s.className = c; s.textContent = t; out.appendChild(s); return s; };
function runLabel() {
  if (RUN.busy) { run.textContent = "Stop ■"; run.classList.add("stop"); return; }
  run.classList.remove("stop");
  run.textContent = RUN.ready ? "Run ▶" : RUN.starting ? "Starting…" : "Loading…";
}
function startWorker() {
  RUN.ready = false; RUN.starting = true; runLabel();
  let w;
  try { w = new Worker("runner.js"); } catch (e) { return fallback(); }
  RUN.w = w;
  const t = setTimeout(() => { if (!RUN.ready && RUN.w === w) fallback(); }, 60000);
  w.onmessage = e => {
    const m = e.data; if (RUN.w !== w) return;
    if (m.type === "ready") { clearTimeout(t); RUN.ready = true; RUN.starting = false; runLabel(); if (/Starting Python|Restarting/.test(out.textContent)) { out.textContent = ""; add("Python ready. Ctrl+Enter runs the tests.\n", "dim"); } }
    else if (m.type === "fatal") { clearTimeout(t); fallback(); }
    else if (RUN.busy && m.id === RUN.busy.id) {
      if (m.type === "out" || m.type === "err") RUN.busy.write(m.text, m.type === "err");
      else if (m.type === "done") { const b = RUN.busy; RUN.busy = null; clearTimeout(b.timer); b.resolve(m); }
    }
  };
  w.onerror = e => { if (!RUN.ready && RUN.w === w) { e.preventDefault && e.preventDefault(); clearTimeout(t); fallback(); } };
}
async function fallback() {
  if (RUN.mode === "main") return;
  RUN.mode = "main"; try { RUN.w && RUN.w.terminate(); } catch (e) {} RUN.w = null; RUN.starting = true; runLabel();
  const js = src => new Promise((res, rej) => { const s = document.createElement("script"); s.src = src; s.onload = res; s.onerror = rej; document.body.appendChild(s); });
  try {
    await js("pyodide/stdlib.js");
    const of = window.fetch.bind(window);
    window.fetch = (u, o) => {
      if (String(u).includes("python_stdlib.zip") && self.__STDLIB_B64) { const b = atob(self.__STDLIB_B64), a = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); return Promise.resolve(new Response(a, { status: 200, headers: { "Content-Type": "application/zip" } })); }
      return of(u, o);
    };
    await js("pyodide/pyodide.js");
    RUN.py = await loadPyodide({ indexURL: new URL("pyodide/", location.href).href });
    RUN.ready = true; RUN.starting = false; runLabel(); out.textContent = ""; add("Python ready (a runaway loop can't be stopped in this view).\n", "dim");
  } catch (e) { RUN.starting = false; run.textContent = "Python failed"; out.textContent = ""; add("Python failed to load. Reload the page.\n", "err"); }
}
function execPy(code, limit, write) {
  if (RUN.mode === "main") {
    return (async () => {
      const py = RUN.py; py.setStdout({ batched: t => write(t + "\n") }); py.setStderr({ batched: t => write(t + "\n", true) });
      const g = py.globals.get("dict")(); g.set("__name__", "__main__");
      try { await py.runPythonAsync(code, { globals: g }); return { ok: true }; } catch (err) { return { ok: false, error: String(err.message || err) }; }
      finally { g.destroy(); }
    })();
  }
  return new Promise(resolve => {
    const id = ++RUN.seq;
    RUN.busy = { id, resolve, write, timer: setTimeout(() => killRun("timeout"), limit * 1000) };
    RUN.w.postMessage({ type: "run", id, code });
  });
}
function killRun(why) {
  const b = RUN.busy; if (!b) return;
  RUN.busy = null; clearTimeout(b.timer);
  try { RUN.w.terminate(); } catch (e) {}
  RUN.w = null; b.resolve({ ok: false, timeout: why === "timeout", stopped: why !== "timeout" });
  startWorker();
}
const parseTests = text => { const all = [...String(text).matchAll(/^Passed (\d+)\/(\d+)\s*$/gm)]; if (!all.length) return null; const m = all[all.length - 1]; return { p: +m[1], t: +m[2] }; };
async function go() {
  if (RUN.busy) { killRun("stop"); return null; }
  if (!RUN.ready) { say("Python is still starting. Give it a few seconds.", true); return null; }
  sideTab("out");
  out.textContent = ""; $("olab").textContent = "Running…"; $("olab").className = "";
  const m0 = meta(curPid), limit = (m0 && m0.timeout) || 10, code = cm.getValue(), t0 = performance.now();
  let size = 0, cut = false;
  const write = (t, isErr) => {
    if (cut) return; size += t.length;
    if (size > 200000) { cut = true; add("\n(output cut off at 200 KB)\n", "err"); return; }
    const cls = isErr ? "err" : /^PASS\b/.test(t) ? "pass" : /^(FAIL|ERROR)\b/.test(t) ? "fail" : /^Passed \d+\/\d+/.test(t) ? "sum" : "";
    add(t, cls); out.parentNode.scrollTop = out.parentNode.scrollHeight;
  };
  const p = execPy(code, limit, write); runLabel();
  const m = await p; runLabel();
  let ok = !!m.ok, error = false;
  if (m.timeout) { add(`\nStopped after ${limit} s. Is there a loop that never ends?\n`, "err"); ok = false; error = true; }
  else if (m.stopped) { add("\nStopped.\n", "err"); ok = false; error = true; }
  else if (!m.ok) {
    const lines = String(m.error).split("\n"); const i = lines.findIndex(l => l.includes('File "<exec>"'));
    add((i >= 0 ? lines.slice(i).join("\n") : lines.join("\n")).trim() + "\n", "err"); error = true;
  } else if (!out.textContent) add("(no output: add print(...) to see results)", "dim");
  const tests = error ? null : parseTests(out.textContent);
  if (tests && tests.p < tests.t) ok = false;
  const ms = Math.round(performance.now() - t0);
  $("olab").textContent = tests ? `${tests.p}/${tests.t} passed` : "Output";
  $("olab").className = tests ? (tests.p === tests.t ? "pass" : "fail") : error ? "fail" : "";
  const s = S(curPid); s.runs = (s.runs || 0) + 1; s.last = Date.now();
  const solvedNow = ok && tests && tests.p === tests.t;
  const firstSolve = solvedNow && !s.solved;
  if (solvedNow) { s.solved = true; s.solvedAt = s.solvedAt || Date.now(); }
  saveStat();
  addLog(curPid, { kind: "run", ok: !!solvedNow, tests, error, code, text: tests ? `${tests.p}/${tests.t} tests passed` : error ? "error" : "ran", ms });
  if (firstSolve) {
    const nx = nextPid(curPid);
    say(`Every test passes. ${s.sol ? "" : "Solved without the solution. "}Ctrl+S checkpoints it${nx ? `, and Ctrl+G opens "${meta(nx).title}"` : ""}.`);
    add(`\nSolved. Compare your approach with the lesson's "How fast is it?" section, then checkpoint it.\n`, "pass");
  } else if (tests && tests.p < tests.t && !s.solved && (s.runs >= 3) && s.hints < (m0 ? m0.hints.length : 0)) {
    add(`\nStuck? The Hints tab asks one question at a time (${s.hints}/${m0.hints.length} opened).\n`, "dim");
  }
  updateHead(); drawPicker();
  return { ok, tests };
}

// ---------------------------------------------------------------- course loading
async function loadCourse() {
  try {
    const idx = await (await fetch("course/index.json", { cache: "no-store" })).json();
    const mods = await Promise.all(idx.modules.map(m => fetch("course/" + m.file, { cache: "no-store" }).then(r => r.json()).catch(() => null)));
    course = { tracks: idx.tracks || [], modules: [] };
    for (const m of mods) {
      if (!m) continue;
      const mod = { ...m, pids: [] };
      course.modules.push(mod); modById.set(mod.id, mod);
      for (const p of m.problems) { catalog.set(p.pid, { ...p, module: mod }); mod.pids.push(p.pid); order.push(p.pid); }
    }
    if (!order.length) throw new Error("no problems");
    buildDecks();
    const first = !curPid || !meta(curPid);
    open(first ? order[0] : curPid, { quiet: true });
    if (!load("welcomed", false)) $("welcome").hidden = false;
  } catch (e) { say("Couldn't load the course files. If you opened index.html directly, start the trainer with its shortcut or serve.ps1 instead.", true); console.error(e); }
}
const nextPid = pid => { const i = order.indexOf(pid); for (let k = i + 1; k < order.length; k++) if (statusOf(order[k]) !== "solved") return order[k]; return order[i + 1] || null; };

// ---------------------------------------------------------------- opening a problem
function open(pid, opts) {
  opts = opts || {};
  const p = meta(pid); if (!p) return;
  if (curPid && curPid !== pid) store(codeKey(curPid), cm.getValue());
  curPid = pid; store("cur", pid);
  const saved = load(codeKey(pid), null);
  cm.setValue(saved ?? p.stub); cm.clearHistory();
  updateHead(); drawProblem(); drawHints(); drawHist(); resetAsk();
  out.textContent = ""; add(RUN.ready ? "Python ready. Ctrl+Enter runs the tests.\n" : "Starting Python…\n", "dim");
  $("olab").textContent = "Output"; $("olab").className = "";
  sideTab("prob");
  closePicker();
  const fresh = !stat[pid] || (!stat[pid].read && !stat[pid].runs);
  if (fresh && load("teachFirst", true) && !opts.quiet) openStudy("teach");
  else if (!opts.keepStudy) closeStudy();
  if (opts.quiet && fresh && load("welcomed", false)) openStudy("teach");
  setTimeout(() => cm.focus(), 0);
}
function updateHead() {
  const p = meta(curPid); if (!p) return;
  $("title").textContent = p.title;
  $("path").textContent = p.path;
  const s = stat[curPid] || {};
  $("mod").innerHTML = `<span>${esc(p.module.title)}</span><span class="chip ${esc(p.difficulty)}">${esc(p.difficulty)}</span>` +
    (s.solved ? `<span class="chip Easy">solved</span>` : "") + (p.ic && p.ic.length ? `<span>weekly #${esc(p.ic[p.ic.length - 1])}</span>` : "");
  $("hintN").textContent = p.hints.length ? `${Math.min(s.hints || 0, p.hints.length)}/${p.hints.length}` : "";
  runLabel();
}
function drawProblem() {
  const p = meta(curPid), s = stat[curPid] || {};
  const ex = p.examples.length ? `<div class="ex">${p.examples.map(esc).join("\n")}</div>` : "";
  const el = $("p-prob");
  el.innerHTML = `<div class="prose"><h1>${esc(p.title)}</h1>${md(p.statement)}${ex}
    <div class="statmeta"><span class="chip ${esc(p.difficulty)}">${esc(p.difficulty)}</span><span>${p.tests} tests</span><span>${esc(p.module.title)}</span></div>
    <div class="howto"><b>How to work this one.</b> ${s.read ? "You've read the lesson." : "Start with <b>Teach me</b> if the idea is new."} Watch the algorithm run, then close the lesson and write it yourself on the left. Run the tests with <kbd>Ctrl</kbd>+<kbd>Enter</kbd>. When you're stuck, the <b>Hints</b> tab asks you a question before it gives you anything.</div>
    <p style="margin-top:14px"><button class="prim" data-go="teach">Teach me first</button> <button data-go="watch">Watch it run</button> <button id="resetBtn" title="Replace your code with the empty starter file">Start over</button></p></div>`;
  highlight(el);
  $("resetBtn").onclick = () => {
    if (!confirm("Replace your code with the empty starter file? Your attempt log is kept.")) return;
    cm.setValue(p.stub); cm.clearHistory(); store(codeKey(curPid), p.stub); addLog(curPid, { kind: "note", text: "started over from the empty file" }); cm.focus();
  };
}

// ---------------------------------------------------------------- side tabs
function sideTab(t) {
  for (const b of $("sideTabs").querySelectorAll("button")) b.classList.toggle("on", b.dataset.t === t);
  for (const x of ["prob", "hints", "out", "hist", "ask"]) $("p-" + x).hidden = x !== t;
  $("clr").hidden = t !== "out";
  if (t === "ask") setTimeout(() => $("q").focus(), 0);
}
$("sideTabs").addEventListener("click", e => { const b = e.target.closest("button[data-t]"); if (b) sideTab(b.dataset.t); });
$("clr").onclick = () => { out.textContent = ""; $("olab").textContent = "Output"; $("olab").className = ""; };

// ---------------------------------------------------------------- hints (question first, then the answer)
function drawHints() {
  const p = meta(curPid), s = S(curPid), n = Math.min(s.hints || 0, p.hints.length);
  const shownA = s.hintA || 0;
  let h = `<p class="hnote">Each hint is a question. Try to answer it in your head before you reveal the answer. Hints you open are written into your attempt log.</p>`;
  p.hints.forEach((x, i) => {
    if (i >= n) return;
    h += `<div class="hint"><div class="num">Hint ${i + 1} of ${p.hints.length}</div><div class="hq">${inline(x.q)}</div>` +
      (i < shownA ? `<div class="ha">${inline(x.a)}</div>` : `<button data-ha="${i}">Show the answer</button>`) + `</div>`;
  });
  if (n < p.hints.length) h += `<div class="hint" style="text-align:center"><button class="prim" id="nextHint">${n ? "Next hint" : "Show the first hint"}</button></div>`;
  else h += `<div class="hint" style="text-align:center;color:var(--mute)">That's every hint. The lesson's "better way, step by step" section walks the whole approach, and <b>Watch it run</b> shows it working.<br><button data-go="teach">Open the lesson</button> <button data-go="watch">Watch it run</button></div>`;
  $("p-hints").innerHTML = h;
  const nb = $("nextHint");
  if (nb) nb.onclick = () => {
    s.hints = n + 1; saveStat(); addLog(curPid, { kind: "hint", text: `opened hint ${n + 1}: ${p.hints[n].q}` });
    drawHints(); updateHead();
  };
  $("p-hints").querySelectorAll("[data-ha]").forEach(b => b.onclick = () => { s.hintA = Math.max(shownA, +b.dataset.ha + 1); saveStat(); drawHints(); });
}

// ---------------------------------------------------------------- attempt log
function drawHist() {
  const ev = (log[curPid] || []).slice().reverse(), ul = $("hist");
  if (!ev.length) { ul.innerHTML = `<li class="empty">Nothing yet. Runs, hints, checkpoints and questions for this problem show up here.</li>`; return; }
  ul.innerHTML = ev.map((e, k) => {
    const dot = e.kind === "run" ? (e.ok ? "" : "e") : e.kind === "cp" ? "s" : e.kind === "hint" || e.kind === "ask" ? "h" : "l";
    const label = e.kind === "cp" ? `<span class="n">checkpoint</span> ${esc(e.text)}` : esc(e.text || e.kind);
    return `<li><span class="dot ${dot}"></span><span class="s" title="${esc(e.text || "")}">${label}</span><span class="t">${hm(e.at)}${e.code ? ` <button data-restore="${ev.length - 1 - k}" title="Load this version into the editor">Load</button>` : ""}</span></li>`;
  }).join("");
  ul.querySelectorAll("[data-restore]").forEach(b => b.onclick = () => {
    const e = log[curPid][+b.dataset.restore];
    if (e && e.code !== undefined && confirm("Load this version of your code? Your current code is replaced (Ctrl+Z undoes it).")) cm.setValue(e.code);
  });
}

// ---------------------------------------------------------------- checkpoints and saving
$("cp").onclick = () => { $("cpbar").classList.add("open"); $("note").focus(); };
$("cpcancel").onclick = () => { $("cpbar").classList.remove("open"); $("note").value = ""; setTimeout(() => cm.focus(), 0); };
$("note").addEventListener("keydown", e => {
  if (e.key === "Enter") { e.preventDefault(); $("cpsave").click(); }
  if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); $("cpcancel").click(); }
});
$("cpsave").onclick = async () => {
  const note = $("note").value.trim().replace(/\s+/g, " ");
  if (!note) { say("Write a short note first: what went wrong or what you changed.", true); $("note").focus(); return; }
  const r = await go();
  const result = r && r.tests ? (r.tests.p === r.tests.t ? "passed" : `${r.tests.p}/${r.tests.t}`) : "error";
  addLog(curPid, { kind: "cp", text: note, result, code: cm.getValue() });
  $("cpbar").classList.remove("open"); $("note").value = ""; setTimeout(() => cm.focus(), 0);
  say("Checkpoint saved. Save .py downloads the file with its attempt log.");
};
function attemptLog(pid) {
  const lines = [];
  for (const e of log[pid] || []) {
    if (e.kind === "cp") lines.push([e.at, e.result === "passed" ? "passed" : e.result === "error" ? "error" : `failed ${e.result}`, e.text]);
    else if (e.kind === "hint") lines.push([e.at, "hint", e.text.replace(/^opened /, "")]);
    else if (e.kind === "ask") lines.push([e.at, "asked Claude", e.text]);
    else if (e.kind === "sol") lines.push([e.at, "read solution", e.text]);
  }
  return lines.map(([at, what, t], i) => `# ${i + 1}. ${stamp(at)}  ${what}  "${String(t).replace(/"/g, "'").slice(0, 160)}"`).join("\n");
}
function fileText() {
  let code = cm.getValue().replace(/\s*# ---- Attempt log ----[\s\S]*$/, "").replace(/\s+$/, "");
  return `${code}\n\n\n# ---- Attempt log ----\n${attemptLog(curPid)}\n`;
}
function saveFile() {
  const p = meta(curPid), name = p.path.split("/").pop();
  const blob = new Blob([fileText()], { type: "text/x-python" });
  const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = name;
  document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500);
  say(`Downloaded ${name}. In your repo it goes in ${p.module.folder}/.`);
}
$("saveBtn").onclick = saveFile;

// ---------------------------------------------------------------- study overlay: lesson, visualizer, primer, solution
let studyMode = null, player = null;
const fs0 = parseFloat(load("fs", 14.5));
document.documentElement.style.setProperty("--fs", fs0 + "px");
function setFont(d) { const v = Math.max(12, Math.min(20, parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--fs")) + d)); document.documentElement.style.setProperty("--fs", v + "px"); store("fs", v); }
$("fontUp").onclick = () => setFont(1); $("fontDown").onclick = () => setFont(-1);
function openStudy(mode) {
  const p = meta(curPid); if (!p) return;
  if (player) { player.stop(); player = null; }
  studyMode = mode;
  for (const b of $("studyTabs").querySelectorAll("button")) b.classList.toggle("on", b.dataset.s === mode);
  $("study").hidden = false;
  const body = $("sbody"); body.scrollTop = 0;
  const s = S(curPid);
  if (mode === "teach") {
    body.innerHTML = `<div class="prose">${md(p.teach)}<div class="nextup"><button class="run" data-go="code">I'm ready: let me write it</button><button data-go="watch">Watch it again</button></div></div>`;
    highlight(body);
    if (!s.read) { s.read = Date.now(); saveStat(); addLog(curPid, { kind: "note", text: "read the lesson" }); drawPicker(); }
  } else if (mode === "watch") {
    body.innerHTML = `<div class="wrapviz"></div>`;
    player = ICViz.mount(body.firstChild, p.viz, { code: p.solution });
    if (!s.watched) { s.watched = Date.now(); saveStat(); drawPicker(); }
  } else if (mode === "primer") {
    const mod = p.module;
    body.innerHTML = `<div class="prose">${md(mod.lesson)}${mod.viz ? `<h2>See it</h2><div class="primerviz" style="height:520px"></div>` : ""}<p style="color:var(--mute);font-size:.85em;margin-top:24px">Problems in this pattern: ${mod.pids.map(x => `<a href="#" data-open="${esc(x)}">${esc(meta(x).title)}</a>`).join(", ")}</p></div>`;
    highlight(body);
    if (mod.viz) player = ICViz.mount(body.querySelector(".primerviz"), mod.viz, {});
  } else if (mode === "sol") {
    if (!s.sol && !s.solved) {
      body.innerHTML = `<div class="solgate"><h2 style="color:var(--ink)">Show the reference solution?</h2>
        <p>${s.hints < p.hints.length ? `You've opened ${s.hints} of ${p.hints.length} hints. The next hint might be all you need.` : "You've opened every hint."} Reading the answer is fine; it just gets logged so you can see later where you needed help.</p>
        <div class="row">${s.hints < p.hints.length ? `<button class="prim" data-go="hints">Give me the next hint</button>` : ""}<button id="solYes">Show the solution</button></div></div>`;
      $("solYes").onclick = () => { s.sol = Date.now(); saveStat(); addLog(curPid, { kind: "sol", text: "read the reference solution" }); openStudy("sol"); };
    } else {
      body.innerHTML = `<div class="prose"><h1>${esc(p.title)}: reference solution</h1><p><b>Approach:</b> ${inline(p.approach)}</p><p><b>Complexity:</b> ${inline(p.complexity)}</p><pre data-lang="python"><code>${esc(p.solution)}</code></pre>
        <p style="color:var(--mute)">Close this and write it from memory. Typing it out yourself is where it sticks.</p><div class="nextup"><button class="run" data-go="code">Back to code</button></div></div>`;
      highlight(body);
    }
  }
}
function closeStudy() { if (player) { player.stop(); player = null; } $("study").hidden = true; studyMode = null; setTimeout(() => cm.focus(), 0); }
$("studyTabs").addEventListener("click", e => { const b = e.target.closest("button[data-s]"); if (b) openStudy(b.dataset.s); });
$("sclose").onclick = closeStudy;
$("teachBtn").onclick = () => openStudy("teach");
$("watchBtn").onclick = () => openStudy("watch");
$("primerBtn").onclick = () => openStudy("primer");
$("solBtn").onclick = () => openStudy("sol");
document.addEventListener("click", e => {
  const g = e.target.closest("[data-go]");
  if (g) {
    e.preventDefault();
    const t = g.dataset.go;
    if (t === "code") closeStudy();
    else if (t === "hints") { closeStudy(); sideTab("hints"); }
    else openStudy(t);
    return;
  }
  const o = e.target.closest("[data-open]");
  if (o) { e.preventDefault(); open(o.dataset.open, { keepStudy: false }); }
});

// ---------------------------------------------------------------- picker
let pickIdx = 0, pickRows = [];
const pickerOpen = () => $("picker").classList.contains("open");
function drawPicker() {
  if (!pickerOpen()) return;
  const f = $("pfilter").value.trim().toLowerCase();
  let h = ""; pickRows = [];
  let solved = 0;
  for (const mod of course.modules) {
    const ids = mod.pids.filter(pid => { const p = meta(pid); return !f || (p.title + " " + mod.title + " " + p.difficulty).toLowerCase().includes(f); });
    solved += mod.pids.filter(x => statusOf(x) === "solved").length;
    if (!ids.length) continue;
    const done = mod.pids.filter(x => statusOf(x) === "solved").length;
    h += `<div class="pmod">${esc(mod.title)} <span>${done}/${mod.pids.length} solved</span></div>`;
    for (const pid of ids) {
      const p = meta(pid), s = stat[pid] || {};
      h += `<div class="prow${pid === curPid ? " cur" : ""}" data-i="${pickRows.length}"><span class="st ${statusOf(pid)}"></span><b>${esc(p.title)}</b><span class="right">${s.sol ? '<span class="chip">read solution</span>' : ""}${s.hints ? `<span>${s.hints} hint${s.hints > 1 ? "s" : ""}</span>` : ""}<span class="chip ${esc(p.difficulty)}">${esc(p.difficulty)}</span></span></div>`;
      pickRows.push(pid);
    }
  }
  $("plist").innerHTML = h || `<div class="pempty">Nothing matches.</div>`;
  $("pcount").textContent = `${solved}/${order.length} solved`;
  pickIdx = Math.max(0, Math.min(pickIdx, pickRows.length - 1));
  markPick();
}
function markPick() { $("plist").querySelectorAll(".prow").forEach(r => r.classList.toggle("sel", +r.dataset.i === pickIdx)); const el = $("plist").querySelector(".prow.sel"); if (el) el.scrollIntoView({ block: "nearest" }); }
function openPicker() { $("picker").classList.add("open"); $("pfilter").value = ""; drawPicker(); pickIdx = Math.max(0, pickRows.indexOf(curPid)); markPick(); setTimeout(() => $("pfilter").focus(), 0); }
function closePicker() { $("picker").classList.remove("open"); }
$("ttl").onclick = e => { e.stopPropagation(); pickerOpen() ? closePicker() : openPicker(); };
$("pfilter").addEventListener("input", () => { pickIdx = 0; drawPicker(); });
$("pfilter").addEventListener("keydown", e => {
  if (e.key === "ArrowDown") { e.preventDefault(); pickIdx = Math.min(pickRows.length - 1, pickIdx + 1); markPick(); }
  else if (e.key === "ArrowUp") { e.preventDefault(); pickIdx = Math.max(0, pickIdx - 1); markPick(); }
  else if (e.key === "Enter") { e.preventDefault(); if (pickRows[pickIdx]) open(pickRows[pickIdx]); }
  else if (e.key === "Escape") { e.preventDefault(); closePicker(); cm.focus(); }
});
$("plist").addEventListener("click", e => { const r = e.target.closest(".prow"); if (r) open(pickRows[+r.dataset.i]); });
document.addEventListener("mousedown", e => { if (pickerOpen() && !$("picker").contains(e.target) && !$("ttl").contains(e.target)) closePicker(); });

// ---------------------------------------------------------------- Ask Claude (a Socratic tutor, when the trainer runs inside Claude)
let sample = null, thread = [];
async function getSample() { if (!sample) { try { sample = await (window.claude && window.claude.use ? window.claude.use("sample") : null); } catch (e) {} } return sample; }
function resetAsk() {
  thread = [];
  $("thread").innerHTML = `<p class="hintnote">Ask about your code: why a test fails, whether your idea works, what the next step is. You'll get questions and nudges that move you forward without the answer being handed over. Each question goes into your attempt log.</p>
  <p class="hintnote" style="margin-top:10px"><button data-qq="Why is my code failing the tests?">Why is it failing?</button> <button data-qq="Give me the smallest nudge toward the next step.">Nudge me</button> <button data-qq="Is my approach's time and space complexity right? Walk me through it.">Check my complexity</button></p>`;
  $("thread").querySelectorAll("[data-qq]").forEach(b => b.onclick = () => { $("q").value = b.dataset.qq; ask(); });
}
async function ask() {
  const q = $("q").value.trim(); if (!q) return;
  const smp = await getSample();
  const p = meta(curPid);
  const box = document.createElement("div");
  box.innerHTML = `<div class="u">${esc(q)}</div><div class="a">…</div>`;
  $("thread").appendChild(box); $("q").value = "";
  if (smp) addLog(curPid, { kind: "ask", text: q });
  if (!smp) {
    box.querySelector(".a").innerHTML = `The tutor needs Claude, which is available when this trainer runs as an app inside Claude. Here, the <b>Hints</b> tab works the same way: one question at a time, with the answer behind a button. The lesson's step-by-step section and <b>Watch it run</b> cover the full approach.`;
    return;
  }
  const lastRun = (log[curPid] || []).filter(e => e.kind === "run").slice(-1)[0];
  const prompt = `You are a patient Socratic tutor for an experienced software developer who is relearning data structures and algorithms. He wants things fully spelled out, but he learns best when he takes each step himself.
Problem: ${p.title}
Statement: ${p.statement}
The intended approach (do not reveal it outright): ${p.approach} Complexity: ${p.complexity}
Hints he has opened: ${(stat[curPid] || {}).hints || 0} of ${p.hints.length}.
His current code:
<<<
${cm.getValue().slice(0, 9000)}
>>>
Most recent test output:
<<<
${(out.textContent || "").slice(-3000)}
>>>
${thread.length ? "Conversation so far:\n" + thread.map(t => `${t.role}: ${t.text}`).join("\n") + "\n" : ""}His question: ${q}

Answer in plain text (no markdown headings), at most about 150 words. Point at specific lines of his code when it helps. Lead with a question or an observation that gets him to the next step himself. Explain any concept he's missing clearly and concretely. Never write the full solution; short snippets of one or two lines are fine when he is stuck on syntax. If he explicitly asks for the answer, tell him the Solution button shows it.`;
  try {
    const r = await smp(prompt, { cache: false });
    const text = String((r && (r.text || r)) || "").trim();
    box.querySelector(".a").textContent = text || "No answer came back. Try again.";
    thread.push({ role: "Student", text: q }, { role: "Tutor", text });
    if (thread.length > 12) thread.splice(0, thread.length - 12);
  } catch (e) {
    box.querySelector(".a").textContent = e && e.code === "rate_limited" ? "Too many questions in a row. Try again in a minute." : "Couldn't reach Claude: " + ((e && e.message) || e);
  }
  $("thread").scrollTop = $("thread").scrollHeight;
}
$("askf").addEventListener("submit", e => { e.preventDefault(); ask(); });

// ---------------------------------------------------------------- flashcards (Leitner boxes, same idea as CS Skillbuilder)
const CIV = [0, 1, 3, 7, 16, 35, 90], DAY = 864e5;
let cardState = load("cards", {}), sess = null, decks = [];
function buildDecks() {
  decks = course.modules.map(m => ({ id: m.id, title: m.title, cards: (m.cards || []).map(c => ({ ...c, mod: m.title })) }));
  const all = decks.flatMap(d => d.cards);
  const due = () => all.filter(c => !cardState[c.id] || cardState[c.id].due <= Date.now());
  decks.unshift({ id: "due", title: "Due now", get cards() { return due(); } });
  const n = due().length; $("cardsBtn").textContent = n ? `Cards ${n}` : "Cards";
}
function openCards(deck) {
  deck = deck || "due";
  const d = decks.find(x => x.id === deck) || decks[0];
  sess = { deck: d.id, queue: d.cards.slice(), i: 0, shown: false, right: 0 };
  $("cdeck").innerHTML = decks.map(x => `<option value="${esc(x.id)}"${x.id === d.id ? " selected" : ""}>${esc(x.title)} (${x.cards.length})</option>`).join("");
  $("cards").hidden = false; drawCard();
}
function drawCard() {
  const c = sess.queue[sess.i];
  $("cprog").textContent = sess.queue.length ? `${Math.min(sess.i + 1, sess.queue.length)} of ${sess.queue.length}` : "";
  if (!c) {
    $("cbody").innerHTML = `<div class="fcard"><div class="cq">${sess.queue.length ? `Done: ${sess.right} of ${sess.queue.length} right.` : "Nothing due right now."}</div><p style="color:var(--mute)">Cards you missed come back tomorrow; the ones you knew come back later and later.</p></div>`;
    $("cfoot").innerHTML = ""; return;
  }
  $("cbody").innerHTML = `<div class="fcard"><div class="cmod">${esc(c.mod)}</div><div class="cq">${inline(c.q)}</div>${sess.shown ? `<div class="ca">${inline(c.a)}</div>` : `<p style="color:var(--mute);margin-top:16px">Answer it out loud, then click the card or press Space.</p>`}</div>`;
  $("cfoot").innerHTML = sess.shown ? `<button class="miss" data-c="0">Missed it (1)</button><button class="got" data-c="1">Knew it (2)</button>` : "";
}
function gradeCard(ok) {
  const c = sess.queue[sess.i], s = cardState[c.id] || { box: 0 };
  s.box = ok ? Math.min(CIV.length - 1, (s.box || 0) + 1) : 0;
  s.due = Date.now() + (ok ? CIV[s.box] : 1) * DAY; s.last = Date.now();
  cardState[c.id] = s; store("cards", cardState);
  if (ok) sess.right++;
  sess.i++; sess.shown = false; drawCard(); buildDecks();
}
$("cbody").addEventListener("click", e => { if (e.target.closest(".fcard") && sess && !sess.shown && sess.queue[sess.i]) { sess.shown = true; drawCard(); } });
$("cfoot").addEventListener("click", e => { const b = e.target.closest("[data-c]"); if (b) gradeCard(b.dataset.c === "1"); });
$("cdeck").onchange = () => openCards($("cdeck").value);
$("cclose").onclick = () => { $("cards").hidden = true; cm.focus(); };
$("cardsBtn").onclick = () => openCards();

// ---------------------------------------------------------------- keys
$("run").onclick = go;
$("wgo").onclick = () => { store("welcomed", true); $("welcome").hidden = true; openStudy("teach"); };
document.addEventListener("keydown", e => {
  const mod = e.ctrlKey || e.metaKey, k = e.key.toLowerCase();
  if (!$("welcome").hidden) { if (e.key === "Escape" || e.key === "Enter") { e.preventDefault(); $("wgo").click(); } return; }
  if (!$("cards").hidden) {
    if (e.key === "Escape") { e.preventDefault(); $("cclose").click(); }
    else if (e.key === " " && sess && !sess.shown && sess.queue[sess.i]) { e.preventDefault(); sess.shown = true; drawCard(); }
    else if ((e.key === "1" || e.key === "2") && sess && sess.shown) { e.preventDefault(); gradeCard(e.key === "2"); }
    return;
  }
  if (mod && e.key === "Enter") { e.preventDefault(); if (!$("study").hidden) closeStudy(); go(); return; }
  if (mod && k === "p") { e.preventDefault(); pickerOpen() ? closePicker() : openPicker(); return; }
  if (mod && k === "k") { e.preventDefault(); studyMode === "teach" ? closeStudy() : openStudy("teach"); return; }
  if (mod && k === "i") { e.preventDefault(); studyMode === "watch" ? closeStudy() : openStudy("watch"); return; }
  if (mod && k === "e") { e.preventDefault(); openCards(); return; }
  if (mod && k === "s") { e.preventDefault(); if (e.shiftKey) saveFile(); else $("cp").click(); return; }
  if (mod && k === "h") { e.preventDefault(); closeStudy(); sideTab("hints"); return; }
  if (mod && k === "j") { e.preventDefault(); closeStudy(); sideTab("ask"); return; }
  if (mod && k === "l") { e.preventDefault(); $("clr").click(); return; }
  if (mod && k === "g") { e.preventDefault(); const nx = nextPid(curPid); if (nx) open(nx); return; }
  if (mod && (k === "1" || k === "2" || k === "3")) { e.preventDefault(); sideTab({ 1: "prob", 2: "out", 3: "hist" }[k]); return; }
  if (!$("study").hidden) {
    if (e.key === "Escape") { e.preventDefault(); closeStudy(); return; }
    if (player && studyMode === "watch" && !mod && player.key(e)) return;
  }
  if (e.key === "Escape" && pickerOpen()) { closePicker(); cm.focus(); }
});

// ---------------------------------------------------------------- start
// When served by tools/serve.ps1, a ping each minute keeps the little server alive while the window is open.
if (/^(localhost|127\.0\.0\.1)$/.test(location.hostname)) setInterval(() => fetch("__ping", { cache: "no-store" }).catch(() => {}), 60000);
startWorker();
loadCourse();
(async () => {
  if (!window.claude || !window.claude.use) return;
  try {
    const d = await window.claude.use("desktop");
    if (d && d.install && !d.childProcess) {
      const st = await d.install.state();
      if (st === "available" || (st === "installed" && d.install.open)) {
        const b = $("install"); b.hidden = false; b.textContent = st === "installed" ? "Open app" : "Install as app";
        b.onclick = () => (st === "installed" ? d.install.open() : d.install.request()).catch(() => {});
      }
    }
  } catch (e) {}
})();
window.__ic = { md, open, openStudy, closeStudy, go, catalog, order, stat: () => stat };
})();
