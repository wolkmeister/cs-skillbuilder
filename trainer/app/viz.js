/* Step-through visualizer for the Interview Cake trainer.
   A scenario is {title, intro, frames:[{cap, line, panels:[...]}]}; frames are
   recorded at build time by running each algorithm for real (see build/iclib.py).
   ICViz.mount(el, scenarios, {code}) draws a player; ICViz.panel(p, prev) draws
   one panel and can be reused anywhere (lessons, the CS Skillbuilder app). */
(function () {
  "use strict";
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const inline = s => String(s).split("`").map((part, k) => k % 2 ? `<code>${esc(part)}</code>` :
    esc(part).replace(/\*\*(.+?)\*\*/g, "<b>$1</b>").replace(/(^|[\s(])\*([^*\s][^*]*?)\*(?=[\s.,;:!?)]|$)/g, "$1<i>$2</i>")).join("");
  const show = v => v === null ? "None" : v === true ? "True" : v === false ? "False" :
    Array.isArray(v) ? "[" + v.map(show).join(", ") + "]" :
    typeof v === "object" ? "{" + Object.entries(v).map(([k, x]) => `${k}: ${show(x)}`).join(", ") + "}" : String(v);
  const has = (list, x) => Array.isArray(list) && list.some(y => String(y) === String(x));
  const tone = (p, x) => has(p.bad, x) ? "bad" : has(p.ok, x) ? "ok" : has(p.hl, x) ? "hl" : has(p.sel, x) ? "sel" : "";
  const COLORS = { red: "#ff8a80", green: "#7ee2a8", blue: "#7aa2f7", yellow: "#ffd84a", purple: "#bb9af7",
    orange: "#ff9e64", teal: "#73daca", pink: "#f7a8d8", gray: "#5c6773" };
  const label = p => p.label ? `<div class="vz-label">${esc(p.label)}</div>` : "";
  const note = p => p.note ? `<div class="vz-pnote">${inline(p.note)}</div>` : "";

  // ---------- panels ----------
  const R = {};
  R.array = p => {
    const ptrAt = {};
    for (const [name, i] of Object.entries(p.ptr || {})) (ptrAt[i] = ptrAt[i] || []).push(name);
    const [lo, hi] = p.rng || [null, null];
    const cells = p.items.map((v, i) => {
      let t = tone(p, i);
      if (!t && has(p.dim, i)) t = "dim";
      const out = p.rng && (i < lo || i > hi) ? " out" : "";
      const txt = typeof v === "string" ? (v === " " ? "␣" : v) : show(v);
      return `<div class="vz-col"><div class="vz-ptr">${(ptrAt[i] || []).map(esc).join("<br>")}</div>` +
        `<div class="vz-cell ${t}${out}">${esc(txt)}</div>${p.noidx ? "" : `<div class="vz-idx">${i}</div>`}</div>`;
    }).join("");
    const tail = ptrAt[p.items.length] ? `<div class="vz-col"><div class="vz-ptr">${ptrAt[p.items.length].map(esc).join("<br>")}</div><div class="vz-cell ghost">·</div>${p.noidx ? "" : `<div class="vz-idx">${p.items.length}</div>`}</div>` : "";
    return `${label(p)}<div class="vz-arr">${cells || '<div class="vz-empty">(empty)</div>'}${tail}</div>${note(p)}`;
  };
  R.map = p => {
    const [a, b] = p.cols || ["key", "value"];
    const rows = p.rows.map(([k, v]) => `<tr class="${tone(p, k)}"><td>${esc(show(k))}</td><td>${esc(show(v))}</td></tr>`).join("");
    return `${label(p)}<table class="vz-map"><thead><tr><th>${esc(a)}</th><th>${esc(b)}</th></tr></thead><tbody>${rows || `<tr><td colspan="2" class="vz-empty">(empty)</td></tr>`}</tbody></table>${note(p)}`;
  };
  R.set = p => `${label(p)}<div class="vz-chips">${p.items.map(x => `<span class="vz-chip ${tone(p, x)}">${esc(show(x))}</span>`).join("") || '<span class="vz-empty">(empty)</span>'}</div>${note(p)}`;
  R.stack = p => {
    const items = p.items.slice().reverse();
    const t = p.bad ? "bad" : p.ok ? "ok" : p.hl ? "hl" : "";
    return `${label(p)}<div class="vz-stack">${items.map((x, i) => `<div class="vz-sitem ${i === 0 ? t : ""}">${i === 0 ? `<span class="vz-top">${esc(p.top || "top")}</span>` : ""}${esc(show(x))}</div>`).join("") || '<div class="vz-empty">(empty)</div>'}<div class="vz-sbase"></div></div>${note(p)}`;
  };
  R.vars = (p, prev) => {
    const old = {};
    if (prev) for (const q of prev.panels || []) if (q.k === "vars") for (const [n, v] of q.items) old[n] = JSON.stringify(v);
    return `${label(p)}<div class="vz-vars">${p.items.map(([n, v]) => `<span class="vz-var${prev && n in old && old[n] !== JSON.stringify(v) ? " chg" : ""}${prev && !(n in old) ? " new" : ""}"><b>${esc(n)}</b> = ${esc(show(v))}</span>`).join("")}</div>`;
  };
  R.text = p => `<div class="vz-text ${p.tone || ""}">${inline(p.text)}</div>`;

  R.list = p => {
    const n = p.items.length, W = 92, X0 = 18, Y = 70, BW = 58, BH = 36;
    const ptrAt = {};
    for (const [name, i] of Object.entries(p.ptr || {})) if (i !== null && i !== undefined) (ptrAt[i] = ptrAt[i] || []).push(name);
    const maxPtr = Math.max(1, ...Object.values(ptrAt).map(a => a.length));
    const top = 18 + maxPtr * 15, w = X0 * 2 + n * W + 40, h = top + Y + 30;
    const cx = i => X0 + i * W + BW / 2;
    let s = `<svg class="vz-svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}"><defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="currentColor"/></marker></defs>`;
    const y = top + 10;
    (p.next || []).forEach((j, i) => {
      const x1 = X0 + i * W + BW, yc = y + BH / 2;
      if (j === null || j === undefined) {
        if (p.nonull) return;
        s += `<line class="vz-edge" x1="${x1}" y1="${yc}" x2="${x1 + 16}" y2="${yc}"/><text class="vz-null" x="${x1 + 18}" y="${yc + 4}">∅</text>`;
      } else if (j === i + 1) {
        s += `<line class="vz-edge" x1="${x1}" y1="${yc}" x2="${X0 + j * W - 2}" y2="${yc}" marker-end="url(#ah)"/>`;
      } else if (j === i - 1) {
        s += `<line class="vz-edge" x1="${X0 + i * W}" y1="${yc}" x2="${X0 + j * W + BW + 2}" y2="${yc}" marker-end="url(#ah)"/>`;
      } else {
        const a = cx(i), b = cx(j), dip = y + BH + 16 + Math.min(60, Math.abs(i - j) * 10);
        s += `<path class="vz-edge" fill="none" d="M${a},${y + BH} C${a},${dip} ${b},${dip} ${b},${y + BH + 2}" marker-end="url(#ah)"/>`;
      }
    });
    p.items.forEach((v, i) => {
      let t = tone(p, i);
      if (!t && has(p.dim, i)) t = "dim";
      const x = X0 + i * W;
      s += `<rect class="vz-node ${t}" x="${x}" y="${y}" width="${BW}" height="${BH}" rx="7"/><text class="vz-nt" x="${x + BW / 2}" y="${y + BH / 2 + 5}">${esc(show(v))}</text>`;
      (ptrAt[i] || []).forEach((name, k) => { s += `<text class="vz-ptrt" x="${x + BW / 2}" y="${y - 8 - k * 15}">${esc(name)}</text>`; });
    });
    if (ptrAt[n]) ptrAt[n].forEach((name, k) => { s += `<text class="vz-ptrt" x="${X0 + n * W + 10}" y="${y - 8 - k * 15}">${esc(name)}</text>`; });
    if (ptrAt[-1]) ptrAt[-1].forEach((name, k) => { s += `<text class="vz-ptrt" x="${X0 + n * W + 10}" y="${y + BH + 22 + k * 15}">${esc(name)} = None</text>`; });
    return `${label(p)}<div class="vz-scroll">${s}</svg></div>${note(p)}`;
  };

  R.tree = p => {
    const N = p.nodes, pos = {}, R0 = 18, DX = 46, DY = 64;
    let col = 0, maxD = 0;
    if (p.bin) {
      const walk = (id, d) => {
        if (id === null || id === undefined || !N[id]) return;
        const [l, r] = N[id].c;
        walk(l, d + 1); pos[id] = [col++, d]; maxD = Math.max(maxD, d); walk(r, d + 1);
      };
      walk(p.root, 0);
    } else {
      const walk = (id, d) => {
        maxD = Math.max(maxD, d);
        const kids = (N[id].c || []).filter(k => k !== null && N[k]);
        if (!kids.length) { pos[id] = [col++, d]; return; }
        kids.forEach(k => walk(k, d + 1));
        pos[id] = [(pos[kids[0]][0] + pos[kids[kids.length - 1]][0]) / 2, d];
      };
      walk(p.root, 0);
    }
    const hasNotes = Object.keys(p.notes || {}).length > 0;
    const w = Math.max(1, col) * DX + 60, h = (maxD + 1) * DY + 20 + (hasNotes ? 16 : 0);
    const X = id => 30 + pos[id][0] * DX + DX / 2 - 10, Y = id => 28 + pos[id][1] * DY;
    const ehl = new Set((p.ehl || []).map(([a, b]) => a + ">" + b));
    let s = `<svg class="vz-svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}">`;
    for (const id of Object.keys(pos)) for (const k of N[id].c || []) if (k !== null && pos[k] !== undefined)
      s += `<line class="vz-edge${ehl.has(id + ">" + k) ? " hl" : ""}" x1="${X(id)}" y1="${Y(id)}" x2="${X(k)}" y2="${Y(k)}"/>`;
    for (const id of Object.keys(pos)) {
      let t = tone(p, id);
      if (!t && has(p.dim, id)) t = "dim";
      const v = show(N[id].v), r = v.length > 3 ? R0 + 4 : R0;
      s += `<circle class="vz-node ${t}" cx="${X(id)}" cy="${Y(id)}" r="${r}"/><text class="vz-nt" x="${X(id)}" y="${Y(id) + 5}">${esc(v)}</text>`;
      if (p.notes && p.notes[id]) s += `<text class="vz-tnote" x="${X(id)}" y="${Y(id) + r + 14}">${esc(p.notes[id])}</text>`;
    }
    return `${label(p)}<div class="vz-scroll">${s}</svg></div>${note(p)}`;
  };

  R.graph = p => {
    const W = Math.max(520, ...p.nodes.map(n => n.length > 3 ? 640 : 0)), H = Math.max(300, ...p.nodes.map(n => n.length > 3 ? 380 : 0)), pos = {};
    p.nodes.forEach((n, i) => {
      if (p.pos && p.pos[n]) pos[n] = p.pos[n];
      else { const a = -Math.PI / 2 + 2 * Math.PI * i / p.nodes.length; pos[n] = [50 + 40 * Math.cos(a), 50 + 40 * Math.sin(a)]; }
    });
    const X = n => 30 + pos[n][0] / 100 * (W - 60), Y = n => 26 + pos[n][1] / 100 * (H - 52);
    const ehl = new Set((p.ehl || []).flatMap(([a, b]) => [a + ">" + b, p.dir ? "" : b + ">" + a]));
    let s = `<svg class="vz-svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}"><defs><marker id="gah" viewBox="0 0 10 10" refX="26" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L10,5L0,10z" fill="currentColor"/></marker></defs>`;
    for (const [a, b] of p.edges) s += `<line class="vz-edge${ehl.has(a + ">" + b) ? " hl" : ""}" x1="${X(a)}" y1="${Y(a)}" x2="${X(b)}" y2="${Y(b)}"${p.dir ? ' marker-end="url(#gah)"' : ""}/>`;
    for (const n of p.nodes) {
      let t = tone(p, n);
      if (!t && has(p.dim, n)) t = "dim";
      const fill = p.colors && p.colors[n] ? ` style="fill:${COLORS[p.colors[n]] || p.colors[n]};fill-opacity:.9"` : "";
      const long = n.length > 3, rw = long ? Math.max(24, n.length * 4.6 + 10) : 18;
      s += long ? `<rect class="vz-node ${t}${fill ? " filled" : ""}" x="${X(n) - rw}" y="${Y(n) - 15}" width="${2 * rw}" height="30" rx="15"${fill}/>`
                : `<circle class="vz-node ${t}${fill ? " filled" : ""}" cx="${X(n)}" cy="${Y(n)}" r="18"${fill}/>`;
      s += `<text class="vz-nt${fill ? " dark" : ""}${long ? " sm" : ""}" x="${X(n)}" y="${Y(n) + 5}">${esc(n)}</text>`;
      if (p.notes && p.notes[n]) s += `<text class="vz-tnote" x="${X(n)}" y="${Y(n) + 31}">${esc(p.notes[n])}</text>`;
    }
    return `${label(p)}<div class="vz-scroll">${s}</svg></div>${note(p)}`;
  };

  R.grid = p => {
    const key = (r, c) => r + "," + c, sets = {};
    for (const t of ["hl", "ok", "bad", "dim"]) sets[t] = new Set((p[t] || []).map(([r, c]) => key(r, c)));
    const tc = (r, c) => ["bad", "ok", "hl", "dim"].find(t => sets[t].has(key(r, c))) || "";
    const head = p.cols ? `<tr><th class="vz-corner">${esc(p.rt && p.ct ? p.rt + " \\ " + p.ct : p.rt || p.ct || "")}</th>${p.cols.map(c => `<th>${esc(show(c))}</th>`).join("")}</tr>` : "";
    const body = p.cells.map((row, r) => `<tr>${p.rows ? `<th>${esc(show(p.rows[r]))}</th>` : ""}${row.map((v, c) => `<td class="${tc(r, c)}">${v === null || v === undefined ? "" : esc(show(v))}</td>`).join("")}</tr>`).join("");
    return `${label(p)}<div class="vz-scroll"><table class="vz-grid">${head}${body}</table></div>${note(p)}`;
  };

  R.rects = p => {
    const sh = p.shapes;
    let [x0, x1, y0, y1] = p.span || [Math.min(...sh.map(s => s.x)) - 1, Math.max(...sh.map(s => s.x + s.w)) + 1, Math.min(...sh.map(s => s.y)) - 1, Math.max(...sh.map(s => s.y + s.h)) + 1];
    const U = Math.min(40, 460 / (x1 - x0), 280 / (y1 - y0)), W = (x1 - x0) * U + 40, H = (y1 - y0) * U + 30;
    const X = x => 30 + (x - x0) * U, Y = y => H - 20 - (y - y0) * U;
    let s = `<svg class="vz-svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}">`;
    for (let x = Math.ceil(x0); x <= x1; x++) s += `<line class="vz-gl" x1="${X(x)}" y1="${Y(y0)}" x2="${X(x)}" y2="${Y(y1)}"/>${x % 2 === 0 ? `<text class="vz-axis" x="${X(x)}" y="${H - 5}">${x}</text>` : ""}`;
    for (let y = Math.ceil(y0); y <= y1; y++) s += `<line class="vz-gl" x1="${X(x0)}" y1="${Y(y)}" x2="${X(x1)}" y2="${Y(y)}"/>${y % 2 === 0 ? `<text class="vz-axis" x="12" y="${Y(y) + 4}">${y}</text>` : ""}`;
    for (const r of sh) {
      const col = COLORS[r.tone] || COLORS.blue;
      s += `<rect x="${X(r.x)}" y="${Y(r.y + r.h)}" width="${r.w * U}" height="${r.h * U}" style="fill:${col};fill-opacity:${r.solid ? .55 : .18};stroke:${col};stroke-width:2${r.dash ? ";stroke-dasharray:5 4" : ""}"/>`;
      if (r.name) s += `<text class="vz-rlab" x="${X(r.x) + 5}" y="${Y(r.y + r.h) + 15}" style="fill:${col}">${esc(r.name)}</text>`;
    }
    return `${label(p)}<div class="vz-scroll">${s}</svg></div>${note(p)}`;
  };

  R.bars = p => {
    const n = p.values.length, BW = Math.max(16, Math.min(44, 480 / n)), W = n * (BW + 8) + 40, H = 180;
    const mx = Math.max(1, ...p.values, p.target || 0);
    let s = `<svg class="vz-svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}">`;
    p.values.forEach((v, i) => {
      const h = v / mx * (H - 50), x = 20 + i * (BW + 8), t = has(p.ok, i) ? "ok" : has(p.hl, i) ? "hl" : "";
      s += `<rect class="vz-bar ${t}" x="${x}" y="${H - 22 - h}" width="${BW}" height="${h}" rx="3"/><text class="vz-axis" x="${x + BW / 2}" y="${H - 7}">${esc(show(p.labels[i]))}</text><text class="vz-axis" x="${x + BW / 2}" y="${H - 27 - h}">${esc(show(v))}</text>`;
    });
    if (p.target) { const y = H - 22 - p.target / mx * (H - 50); s += `<line class="vz-target" x1="14" y1="${y}" x2="${W - 10}" y2="${y}"/>`; }
    return `${label(p)}<div class="vz-scroll">${s}</svg></div>${note(p)}`;
  };

  function panel(p, prevFrame) {
    if (["array", "set", "stack", "vars", "list"].includes(p.k)) p.items = p.items || [];
    if (p.k === "map") p.rows = p.rows || [];
    const f = R[p.k];
    return `<div class="vz-panel vz-${p.k}">${f ? f(p, prevFrame) : esc(JSON.stringify(p))}</div>`;
  }

  // ---------- code pane ----------
  function codeHTML(code) {
    const lines = String(code).split("\n");
    return lines.map((l, i) => {
      const span = document.createElement("span");
      if (window.CodeMirror && CodeMirror.runMode) CodeMirror.runMode(l || " ", "python", span); else span.textContent = l;
      return `<div class="vz-cl" data-l="${i + 1}"><span class="vz-ln">${i + 1}</span><span class="cm-s-default">${span.innerHTML}</span></div>`;
    }).join("");
  }

  // ---------- player ----------
  function mount(el, scenarios, opts) {
    opts = opts || {};
    let si = 0, fi = 0, timer = null, speed = +(localStorage.getItem("ictrainer-vzspeed") || 1400);
    let codeOn = localStorage.getItem("ictrainer-vzcode") !== "0" && !!opts.code;
    el.innerHTML = `<div class="vz">
      <div class="vz-head">${scenarios.length > 1 ? `<select class="vz-sc" aria-label="Scenario">${scenarios.map((s, i) => `<option value="${i}">${i + 1}. ${esc(s.title)}</option>`).join("")}</select>` : `<b class="vz-title">${esc(scenarios[0].title)}</b>`}<span class="vz-intro"></span></div>
      <div class="vz-cap" aria-live="polite"></div>
      <div class="vz-body"><div class="vz-stage"></div>${opts.code ? `<pre class="vz-code"></pre>` : ""}</div>
      <div class="vz-ctl">
        <button data-a="first" title="First step · Home">⏮</button><button data-a="prev" title="Back · ←">◀</button>
        <button data-a="play" class="vz-play" title="Play or pause · Space">▶ Play</button>
        <button data-a="next" title="Next step · →">▶</button><button data-a="last" title="Last step · End">⏭</button>
        <input type="range" class="vz-slider" min="0" value="0" aria-label="Step">
        <span class="vz-count"></span>
        <select class="vz-speed" aria-label="Speed"><option value="2600">Slow</option><option value="1400">Normal</option><option value="700">Fast</option></select>
        ${opts.code ? `<button data-a="code" class="vz-codebtn" title="Show or hide the code · C">Code</button>` : ""}
      </div></div>`;
    const $ = s => el.querySelector(s);
    $(".vz-speed").value = String(speed);
    if (opts.code) $(".vz-code").innerHTML = codeHTML(opts.code);
    const stop = () => { clearInterval(timer); timer = null; $(".vz-play").textContent = "▶ Play"; };
    const play = () => {
      const fr = scenarios[si].frames;
      if (fi >= fr.length - 1) fi = 0;
      $(".vz-play").textContent = "❚❚ Pause";
      draw();
      timer = setInterval(() => { if (fi >= scenarios[si].frames.length - 1) return stop(); fi++; draw(); }, speed);
    };
    function draw() {
      const sc = scenarios[si], fr = sc.frames, f = fr[fi];
      $(".vz-intro").innerHTML = sc.intro ? inline(sc.intro) : "";
      $(".vz-cap").innerHTML = `<span class="vz-step">Step ${fi + 1}</span>${inline(f.cap)}`;
      $(".vz-stage").innerHTML = f.panels.map(p => panel(p, fi ? fr[fi - 1] : null)).join("");
      $(".vz-slider").max = String(fr.length - 1); $(".vz-slider").value = String(fi);
      $(".vz-count").textContent = `${fi + 1} / ${fr.length}`;
      $('[data-a="prev"]').disabled = $('[data-a="first"]').disabled = fi === 0;
      $('[data-a="next"]').disabled = $('[data-a="last"]').disabled = fi === fr.length - 1;
      const code = $(".vz-code");
      if (code) {
        code.hidden = !codeOn;
        el.querySelector(".vz-body").classList.toggle("withcode", codeOn);
        const b = $(".vz-codebtn"); if (b) b.classList.toggle("on", codeOn);
        code.querySelectorAll(".vz-cl.on").forEach(x => x.classList.remove("on"));
        if (f.line) { const l = code.querySelector(`.vz-cl[data-l="${f.line}"]`); if (l) { l.classList.add("on"); if (codeOn) { const top = l.offsetTop - code.clientHeight / 2; code.scrollTo({ top: Math.max(0, top), behavior: "smooth" }); } } }
      }
      if (opts.onStep) opts.onStep(si, fi);
    }
    const act = a => {
      const n = scenarios[si].frames.length;
      if (a === "play") return timer ? stop() : play();
      stop();
      if (a === "first") fi = 0; else if (a === "prev") fi = Math.max(0, fi - 1);
      else if (a === "next") fi = Math.min(n - 1, fi + 1); else if (a === "last") fi = n - 1;
      else if (a === "code") { codeOn = !codeOn; localStorage.setItem("ictrainer-vzcode", codeOn ? "1" : "0"); }
      draw();
    };
    el.querySelector(".vz-ctl").addEventListener("click", e => { const b = e.target.closest("button[data-a]"); if (b) act(b.dataset.a); });
    $(".vz-slider").addEventListener("input", e => { stop(); fi = +e.target.value; draw(); });
    $(".vz-speed").addEventListener("change", e => { speed = +e.target.value; localStorage.setItem("ictrainer-vzspeed", String(speed)); if (timer) { stop(); play(); } });
    const sc = $(".vz-sc");
    if (sc) sc.addEventListener("change", e => { stop(); si = +e.target.value; fi = 0; draw(); });
    draw();
    return {
      key(e) {
        if (e.target && /INPUT|SELECT|TEXTAREA/.test(e.target.tagName) && e.target.type !== "range") return false;
        const m = { ArrowRight: "next", ArrowLeft: "prev", Home: "first", End: "last", " ": "play", c: "code", C: "code" }[e.key];
        if (!m || (m === "code" && !opts.code)) return false;
        e.preventDefault(); act(m); return true;
      },
      stop, select(i) { stop(); si = Math.max(0, Math.min(scenarios.length - 1, i)); fi = 0; if (sc) sc.value = String(si); draw(); },
    };
  }

  window.ICViz = { mount, panel, inline };
})();
