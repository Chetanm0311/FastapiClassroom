const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const state = { modules: [], current: null, tab: "lesson", server: { running: false, module: null }, codeFile: null };

const STATUS_HINT = {
  200: "OK: kaam ho gaya", 201: "Created: nayi cheez ban gayi", 204: "No Content: ho gaya, bhejne ko kuch nahi",
  400: "Bad Request", 401: "Unauthorized: tum kaun ho?", 403: "Forbidden: andar jaana mana hai",
  404: "Not Found: wo cheez hai hi nahi", 409: "Conflict: pehle se maujood hai",
  418: "Teapot: apna custom error 🫖", 422: "Validation error: form galat bhara hai", 500: "Server Error: hamari galti 🔥",
};

async function api(path, opts) {
  const r = await fetch(path, opts);
  let data = null;
  try { data = await r.json(); } catch { /* empty body */ }
  if (!r.ok) throw new Error((data && data.detail) || r.statusText);
  return data;
}
const post = (path, body) => api(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: body ? JSON.stringify(body) : undefined });

/* ---------------- boot ---------------- */
async function init() {
  state.modules = await api("/api/modules");
  buildSidebar();
  await buildLabSidebar();
  $$("#tabs button").forEach(b => b.onclick = () => go(state.current, b.dataset.tab));
  $("#fs-plus").onclick = () => setFont(+1);
  $("#fs-minus").onclick = () => setFont(-1);
  document.addEventListener("keydown", onKey);
  window.addEventListener("hashchange", route);
  setFont(0);
  await refreshStatus();
  setInterval(refreshStatus, 3000);
  route();
}

function setFont(delta) {
  const cur = parseInt(localStorage.getItem("fs") || "17", 10);
  const next = Math.min(30, Math.max(13, cur + delta * 2));
  localStorage.setItem("fs", next);
  document.documentElement.style.setProperty("--fs", next + "px");
}

function onKey(e) {
  if (document.body.classList.contains("lab-mode")) return;
  if (["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement.tagName)) return;
  const i = state.modules.findIndex(m => m.id === state.current);
  if (e.key === "ArrowRight" && i < state.modules.length - 1) go(state.modules[i + 1].id, state.tab);
  if (e.key === "ArrowLeft" && i > 0) go(state.modules[i - 1].id, state.tab);
}

function go(id, tab = "lesson") { location.hash = `#${id}/${tab}`; }

function route() {
  const [id, tab] = location.hash.slice(1).split("/");
  document.body.classList.toggle("lab-mode", id === "lab");
  if (id === "lab") { routeLab(tab); return; }
  const mod = state.modules.find(m => m.id === id) || state.modules[0];
  state.current = mod.id;
  state.tab = ["lesson", "code", "play", "exercise"].includes(tab) ? tab : "lesson";
  $('#tabs button[data-tab="exercise"]').style.display = mod.has_exercise ? "" : "none";
  if (state.tab === "exercise" && !mod.has_exercise) state.tab = "lesson";
  $$("#sidebar a").forEach(a => a.classList.toggle("active", a.dataset.id === mod.id));
  $$("#tabs button").forEach(b => b.classList.toggle("active", b.dataset.tab === state.tab));
  $$(".panel").forEach(p => p.classList.toggle("active", p.id === state.tab));
  window.scrollTo(0, 0);
  if (state.tab === "lesson") renderLesson(mod);
  if (state.tab === "code") renderCode(mod);
  if (state.tab === "play") renderPlay(mod);
  if (state.tab === "exercise") renderExercise(mod);
}

function buildSidebar() {
  $("#sidebar").innerHTML = state.modules.map(m =>
    `<a href="#${m.id}/lesson" data-id="${m.id}"><span class="num">${m.number}</span>${m.short}<span class="dot"></span></a>`).join("");
}

async function refreshStatus() {
  try { state.server = await api("/api/status"); } catch { return; }
  const pill = $("#srv-pill");
  pill.className = "pill " + (state.server.running ? "on" : "off");
  pill.textContent = state.server.running ? `● server chal raha: ${state.server.module}` : "server band";
  $$("#sidebar a[data-id]").forEach(a => { $(".dot", a).textContent = a.dataset.id === state.server.module && state.server.running ? "🟢" : ""; });
  if (state.tab === "play") updateServerBar();
}

/* ---------------- lesson ---------------- */
async function renderLesson(mod) {
  const el = $("#lesson");
  el.innerHTML = "<p>Load ho raha hai…</p>";
  try {
    const { html } = await api(`/api/modules/${mod.id}/lesson`);
    el.innerHTML = html;
  } catch (e) { el.innerHTML = `<p class="error">${e.message}</p>`; return; }
  await decorate(el);
  const i = state.modules.findIndex(m => m.id === mod.id);
  const nav = document.createElement("p");
  nav.style.cssText = "display:flex;justify-content:space-between;margin-top:40px";
  nav.innerHTML = `${i > 0 ? `<a href="#${state.modules[i - 1].id}/lesson">← ${state.modules[i - 1].short}</a>` : "<span></span>"}
    ${i < state.modules.length - 1 ? `<a href="#${state.modules[i + 1].id}/lesson">${state.modules[i + 1].short} →</a>` : ""}`;
  el.appendChild(nav);
}

async function decorate(root) {
  $$("pre code.language-mermaid", root).forEach(code => {
    const div = document.createElement("div");
    div.className = "mermaid";
    div.textContent = code.textContent;
    code.parentElement.replaceWith(div);
  });
  if (window.mermaid) {
    try { mermaid.initialize({ startOnLoad: false }); await mermaid.run({ nodes: $$(".mermaid", root) }); } catch { /* ignore bad diagram */ }
  }
  $$("pre", root).forEach(pre => {
    if (window.hljs) { const c = $("code", pre); if (c) hljs.highlightElement(c); }
    const btn = document.createElement("button");
    btn.className = "copy-btn"; btn.textContent = "📋 copy";
    btn.onclick = async () => { await navigator.clipboard.writeText(pre.innerText.replace(/📋 copy|✅ copied/, "").trimEnd()); btn.textContent = "✅ copied"; setTimeout(() => btn.textContent = "📋 copy", 1200); };
    pre.appendChild(btn);
  });
}

/* ---------------- code ---------------- */
async function renderCode(mod) {
  const el = $("#code");
  el.innerHTML = "<p>Load ho raha hai…</p>";
  let files;
  try { ({ files } = await api(`/api/modules/${mod.id}/code`)); } catch (e) { el.innerHTML = `<p class="error">${e.message}</p>`; return; }
  const names = Object.keys(files);
  if (!names.length) { el.innerHTML = "<p>Is module mein Python file nahi hai. Ye module sirf setup ka hai 🙂</p>"; return; }
  const show = async name => {
    state.codeFile = name;
    $$(".file-tabs button", el).forEach(b => b.classList.toggle("active", b.textContent === name));
    const box = $("#code-box", el);
    box.innerHTML = "<pre><code class='language-python'></code></pre>";
    $("code", box).textContent = files[name];
    await decorate(box);
  };
  el.innerHTML = `<div class="file-tabs">${names.map(n => `<button>${n}</button>`).join("")}</div><div id="code-box"></div>`;
  $$(".file-tabs button", el).forEach(b => b.onclick = () => show(b.textContent));
  show(names.includes("main.py") ? "main.py" : names[0]);
}

/* ---------------- playground ---------------- */
function renderPlay(mod) {
  const el = $("#play");
  if (!mod.can_run) { el.innerHTML = "<p>Is module mein chalane layak API nahi hai. Agle module par jao 🙂</p>"; return; }
  const presets = mod.presets.map((p, i) => `<button data-i="${i}"><span class="m ${p.method}">${p.method}</span>${p.label}</button>`).join("");
  el.innerHTML = `
    <div class="srvbar">
      <button class="btn go" id="start">▶ Start server (is module ka)</button>
      <button class="btn stop" id="stop">■ Stop</button>
      <span id="srv-msg" class="explain"></span>
      <div class="spacer"></div>
      <a id="docs-link" href="#" target="_blank">📘 /docs kholo</a>
    </div>
    <div class="play-grid">
      <div class="presets"><h4>⚡ Ek click mein</h4>${presets || "<em>Koi preset nahi</em>"}</div>
      <div>
        <div class="req">
          <select id="pm"><option>GET</option><option>POST</option><option>PUT</option><option>PATCH</option><option>DELETE</option></select>
          <input id="pp" value="/" spellcheck="false">
          <button class="btn send" id="send">Send ▶</button>
        </div>
        <label class="l">Headers (JSON, optional)</label>
        <textarea id="ph" rows="2" placeholder='{"x-staff-key": "chai123"}'></textarea>
        <label class="l">Body (JSON, optional)</label>
        <textarea id="pb" rows="6" placeholder='{"item": "Masala Chai", "qty": 2}'></textarea>
        <div class="resp" id="resp"><span class="explain">Response yahan dikhega.</span></div>
      </div>
    </div>
    <details id="logbox"><summary>🪵 Server log</summary><pre id="log">(khali)</pre></details>`;
  $$(".presets button", el).forEach(b => b.onclick = () => { fillPreset(mod.presets[+b.dataset.i]); sendRequest(); });
  $("#start", el).onclick = () => startServer(mod);
  $("#stop", el).onclick = stopServer;
  $("#send", el).onclick = sendRequest;
  $("#logbox", el).ontoggle = loadLog;
  updateServerBar();
}

function fillPreset(p) {
  $("#pm").value = p.method;
  $("#pp").value = p.path;
  $("#ph").value = p.headers ? JSON.stringify(p.headers) : "";
  $("#pb").value = p.body ? JSON.stringify(p.body, null, 2) : "";
}

function updateServerBar() {
  const msg = $("#srv-msg");
  if (!msg) return;
  const mine = state.server.running && state.server.module === state.current;
  const other = state.server.running && !mine;
  const link = $("#docs-link");
  if (link) { link.style.display = mine ? "" : "none"; if (mine) link.href = `http://127.0.0.1:${state.server.port}/docs`; }
  msg.textContent = mine ? `✅ Server chal raha hai: http://127.0.0.1:${state.server.port}` : other ? `⚠️ Abhi ${state.server.module} chal raha hai. Start dabao to ye module chalega.` : "Server band hai.";
}

async function startServer(mod) {
  const btn = $("#start"), msg = $("#srv-msg");
  btn.disabled = true; msg.textContent = "⏳ Server start ho raha hai…";
  try { await post(`/api/run/${mod.id}`); await refreshStatus(); }
  catch (e) { msg.innerHTML = `<span class="error">${escapeHtml(e.message)}</span>`; }
  btn.disabled = false;
}
async function stopServer() { await post("/api/stop"); await refreshStatus(); }
async function loadLog() {
  if (!$("#logbox").open) return;
  const { log } = await api("/api/logs");
  $("#log").textContent = log || "(khali)";
}

async function sendRequest() {
  const out = $("#resp");
  let headers = {};
  const ht = $("#ph").value.trim();
  if (ht) { try { headers = JSON.parse(ht); } catch { out.innerHTML = `<span class="error">Headers valid JSON hone chahiye</span>`; return; } }
  const body = $("#pb").value.trim() || null;
  out.innerHTML = "⏳ …";
  try {
    const r = await post("/api/proxy", { method: $("#pm").value, path: $("#pp").value.trim(), headers, body });
    let text = r.text;
    try { text = JSON.stringify(JSON.parse(r.text), null, 2); } catch { /* not JSON */ }
    const cls = "s" + String(r.status)[0];
    out.innerHTML = `<div><span class="badge ${cls}">${r.status}</span><span class="explain">${STATUS_HINT[r.status] || ""} · ${r.ms} ms</span></div><pre></pre>`;
    $("pre", out).textContent = text || "(khali body)";
  } catch (e) {
    out.innerHTML = `<span class="error">${escapeHtml(e.message)}</span>`;
  }
  if ($("#logbox") && $("#logbox").open) loadLog();
}

const escapeHtml = s => s.replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

/* ---------------- exercise ---------------- */
const ex = { data: null, mid: null, idx: 0, hintsShown: 0, attempts: 0 };
const exKey = (what, id) => `${what}:${ex.mid}:${id}`;
const mdLite = s => escapeHtml(s).replace(/`([^`]+)`/g, "<code>$1</code>").replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>");

async function renderExercise(mod) {
  const el = $("#exercise");
  if (!ex.data || ex.mid !== mod.id) {
    el.innerHTML = "<p>Load ho raha hai…</p>";
    try { ex.data = await api(`/api/modules/${mod.id}/exercises`); ex.mid = mod.id; ex.idx = 0; }
    catch (e) { el.innerHTML = `<p class="error">${escapeHtml(e.message)}</p>`; return; }
  }
  drawExercise();
}

function drawExercise() {
  const el = $("#exercise");
  const list = ex.data.exercises, cur = list[ex.idx];
  ex.hintsShown = 0; ex.attempts = 0;
  const saved = localStorage.getItem(exKey("code", cur.id));
  const dataset = ex.data.data;
  let dataHtml = "";
  if (dataset) {
    const cols = Object.keys(dataset.rows[0]);
    const rows = dataset.rows.map(p => `<tr>${cols.map(c => `<td>${escapeHtml(String(p[c]))}</td>`).join("")}</tr>`).join("");
    dataHtml = `<details><summary>📦 Data dekho (${escapeHtml(dataset.title)})</summary>
      <div class="table-wrap"><table class="data"><thead><tr>${cols.map(c => `<th>${c}</th>`).join("")}</tr></thead><tbody>${rows}</tbody></table></div></details>`;
  }
  el.innerHTML = `
    <div class="ex-levels">${list.map((e, i) => {
      const done = localStorage.getItem(exKey("done", e.id)) ? "✅ " : "";
      return `<button class="${i === ex.idx ? "active" : ""}" data-i="${i}">${done}${escapeHtml(e.title)}</button>`;
    }).join("")}</div>
    <p class="ex-story">${mdLite(cur.story)}</p>
    <div class="ex-task"><b>🎯 Tumhara kaam:</b><ul>${cur.task.map(t => `<li>${mdLite(t)}</li>`).join("")}</ul></div>
    ${dataHtml}
    <label class="l">✍️ Apna code likho (Tab = 4 spaces · Cmd/Ctrl + Enter = Run)</label>
    <textarea id="ex-code" class="editor" rows="26" spellcheck="false" wrap="off"></textarea>
    <div class="ex-actions">
      <button class="btn send" id="ex-run">▶ Run tests</button>
      <button class="btn alt" id="ex-hint">💡 Hint</button>
      <button class="btn alt" id="ex-sol">👀 Solution</button>
      <button class="btn alt" id="ex-reset">↺ Reset</button>
    </div>
    <div id="ex-hints"></div>
    <div id="ex-solution"></div>
    <div class="try-box">
      <b>🔍 Apna code try karo</b>
      <div class="explain">Ek line = ek request. Upar se neeche chalti hain aur data yaad rehta hai. Format: <code>POST /products {"name": "Mouse", "price": 799}</code> · header: <code>-H naam:value</code></div>
      <textarea id="ex-try-lines" rows="4" spellcheck="false"></textarea>
      <button class="btn alt" id="ex-try">Try ▶</button>
      <div id="ex-try-out"></div>
    </div>
    <div id="ex-results"></div>`;
  $("#ex-try-lines").value = cur.try_default || "GET /";
  const ed = $("#ex-code");
  ed.value = saved ?? cur.starter;
  ed.oninput = () => localStorage.setItem(exKey("code", cur.id), ed.value);
  ed.onkeydown = e => {
    if (e.key === "Tab") {
      e.preventDefault();
      const s = ed.selectionStart;
      ed.setRangeText("    ", s, ed.selectionEnd, "end");
      ed.oninput();
    }
    if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) { e.preventDefault(); runExercise(); }
  };
  $$(".ex-levels button", el).forEach(b => b.onclick = () => { ex.idx = +b.dataset.i; drawExercise(); });
  $("#ex-run").onclick = runExercise;
  $("#ex-try").onclick = tryRoute;
  $("#ex-hint").onclick = () => showHint(cur);
  $("#ex-sol").onclick = () => showSolution(cur);
  $("#ex-reset").onclick = () => { if (confirm("Code starter par wapas jaye? Tumhara code mit jayega.")) { ed.value = cur.starter; ed.oninput(); $("#ex-results").innerHTML = ""; } };
}

function showHint(cur) {
  if (ex.hintsShown >= cur.hints.length) return;
  ex.hintsShown++;
  $("#ex-hints").innerHTML = `<div class="hint-box"><b>💡 Hints</b><ol>${cur.hints.slice(0, ex.hintsShown).map(h => `<li>${mdLite(h)}</li>`).join("")}</ol></div>`;
  $("#ex-hint").textContent = ex.hintsShown >= cur.hints.length ? "💡 Saare hints dikh gaye" : `💡 Hint (${ex.hintsShown}/${cur.hints.length})`;
}

async function showSolution(cur) {
  if (!confirm("Solution dekhne se pehle: kya tumne khud try kiya? Phir bhi dekhna hai?")) return;
  const { code } = await api(`/api/modules/${ex.mid}/exercises/${cur.id}/solution`);
  const box = $("#ex-solution");
  box.innerHTML = `<div class="sol-box"><b>👀 Solution</b><pre><code class="language-python"></code></pre><button class="btn alt" id="ex-use-sol">Editor mein daalo</button></div>`;
  $("code", box).textContent = code;
  await decorate(box);
  $("#ex-use-sol").onclick = () => { const ed = $("#ex-code"); ed.value = code; ed.oninput(); };
}

async function runExercise() {
  const cur = ex.data.exercises[ex.idx], out = $("#ex-results"), btn = $("#ex-run");
  btn.disabled = true; out.innerHTML = "⏳ Tests chal rahe hain…";
  try {
    const r = await post(`/api/modules/${ex.mid}/exercises/${cur.id}/run`, { code: $("#ex-code").value });
    ex.attempts++;
    if (r.error) { out.innerHTML = `<div class="res-box bad"><b>💥 Code chala hi nahi</b><pre class="err"></pre></div>`; $(".err", out).textContent = r.error; }
    else {
      const items = r.results.map(t => `<li class="${t.ok ? "ok" : t.bonus ? "bonus" : "bad"}">
        <span>${t.ok ? "✅" : t.bonus ? "⭐" : "❌"}</span> <b>${escapeHtml(t.label)}</b>
        <code>${escapeHtml(t.summary)}</code>${t.ok ? "" : `<div class="why">${escapeHtml(t.detail)}</div>`}</li>`).join("");
      const head = r.all_passed
        ? `🎉 Shabash! ${r.passed}/${r.total} tests pass${r.passed < r.total ? " (bonus baaki hai ⭐)" : ""}`
        : `${r.passed}/${r.total} tests pass. Thoda aur!`;
      out.innerHTML = `<div class="res-box ${r.all_passed ? "good" : "bad"}"><h3>${head}</h3>
        ${r.server_error ? `<div class="why">💥 Tumhare code mein error: <code>${escapeHtml(r.server_error)}</code></div>` : ""}<ul class="tests">${items}</ul></div>`;
      if (r.all_passed) { localStorage.setItem(exKey("done", cur.id), "1"); markChip(); }
      else if (ex.attempts >= 2 && ex.hintsShown === 0) out.insertAdjacentHTML("beforeend", `<p class="explain">💡 Atak gaye? "Hint" button dabao.</p>`);
    }
  } catch (e) { out.innerHTML = `<span class="error">${escapeHtml(e.message)}</span>`; }
  btn.disabled = false;
}

function markChip() {
  const b = $$(".ex-levels button")[ex.idx];
  if (b && !b.textContent.startsWith("✅")) b.textContent = "✅ " + b.textContent;
}

function parseTryLines(text) {
  const steps = [];
  for (const raw of text.split("\n")) {
    let line = raw.trim();
    if (!line || line.startsWith("#")) continue;
    const headers = {};
    line = line.replace(/\s-H\s+([^\s:]+):\s*(\S+)/g, (_, k, v) => { headers[k] = v; return ""; });
    const m = line.match(/^(GET|POST|PUT|PATCH|DELETE)\s+(\S+)\s*(.*)$/i);
    if (!m) throw new Error(`Ye line samajh nahi aayi: ${raw}`);
    let body = null;
    if (m[3].trim()) { try { body = JSON.parse(m[3]); } catch { throw new Error(`JSON galat hai: ${m[3]}`); } }
    steps.push({ method: m[1].toUpperCase(), path: m[2], body, headers });
  }
  return steps;
}

async function tryRoute() {
  const out = $("#ex-try-out");
  let steps;
  try { steps = parseTryLines($("#ex-try-lines").value); }
  catch (e) { out.innerHTML = `<span class="error">${escapeHtml(e.message)}</span>`; return; }
  if (!steps.length) { out.innerHTML = `<span class="error">Kam se kam ek line likho, jaise: GET /</span>`; return; }
  out.innerHTML = "⏳ …";
  try {
    const r = await post("/api/exercises/try", { code: $("#ex-code").value, steps });
    if (r.error) { out.innerHTML = `<pre class="err"></pre>`; $(".err", out).textContent = r.error; return; }
    const texts = r.responses.map(x => { try { return JSON.stringify(JSON.parse(x.text), null, 2); } catch { return x.text || "(khaali body)"; } });
    out.innerHTML = r.responses.map(x => `<div class="try-item"><div><code>${x.method} ${escapeHtml(x.path)}</code>
      <span class="badge s${String(x.status)[0]}">${x.status}</span><span class="explain">${STATUS_HINT[x.status] || ""}${x.exception ? " · " + escapeHtml(x.exception) : ""}</span></div><pre class="try-pre"></pre></div>`).join("");
    $$(".try-pre", out).forEach((p, idx) => { p.textContent = texts[idx]; });
  } catch (e) { out.innerHTML = `<span class="error">${escapeHtml(e.message)}</span>`; }
}

init();
