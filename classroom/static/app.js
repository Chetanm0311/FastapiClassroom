const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const state = { tracks: [], track: localStorage.getItem("track") || "fastapi", lang: localStorage.getItem("lang") || "en", languages: [], modules: [], current: null, tab: "lesson", server: { running: false, module: null }, codeFile: null };

const statusHint = code => (code in { 200: 1, 201: 1, 204: 1, 400: 1, 401: 1, 403: 1, 404: 1, 409: 1, 418: 1, 422: 1, 500: 1 } ? t("status." + code) : "");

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
  let config;
  [state.tracks, state.modules, state.languages, config] = await Promise.all([
    api("/api/tracks"), api("/api/modules"), api("/api/languages"), api("/api/config").catch(() => ({ public_mode: false })),
  ]);
  state.publicMode = !!config.public_mode;
  state.repoUrl = config.repo_url || "";
  if (state.publicMode) setupPublicMode();
  buildLangSelect();
  applyStaticI18n();
  await loadLabs();
  buildTrackTabs();
  buildSidebar();
  $$("#tabs button").forEach(b => b.onclick = () => go(state.current, b.dataset.tab));
  $("#fs-plus").onclick = () => setFont(+1);
  $("#fs-minus").onclick = () => setFont(-1);
  document.addEventListener("keydown", onKey);
  window.addEventListener("hashchange", route);
  setFont(0);
  if (!state.publicMode) {
    await refreshStatus();
    setInterval(refreshStatus, 3000);
    setInterval(refreshOllama, 10000);
  }
  route();
}

/* Public (online, read-only) mode: lessons and code can be read, but nothing runs on the server. */
function setupPublicMode() {
  document.body.classList.add("public-mode");
  $("#srv-pill").style.display = "none";
  const banner = $("#public-banner");
  banner.innerHTML = t("public.banner", {
    link: `<a href="${escapeHtml(state.repoUrl)}" target="_blank" rel="noopener">${t("public.github")}</a>`,
    cmd: "<code>cd classroom &amp;&amp; uvicorn app:app --port 9000</code>",
  });
  banner.style.display = "";
}

const localOnlyNote = what => `<div class="local-only">${t("public.local_only", { what: escapeHtml(what) })}</div>`;

function buildLangSelect() {
  const sel = $("#lang-select");
  sel.innerHTML = state.languages.map(l => `<option value="${l.id}">${l.title}</option>`).join("");
  sel.value = state.lang;
  sel.onchange = () => {
    state.lang = sel.value;
    localStorage.setItem("lang", state.lang);
    applyStaticI18n();
    buildSidebar();
    refreshStatus();
    refreshOllama(true);
    route();
  };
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
  const list = trackModules();
  const i = list.findIndex(m => m.id === state.current);
  if (e.key === "ArrowRight" && i < list.length - 1) go(list[i + 1].id, state.tab);
  if (e.key === "ArrowLeft" && i > 0) go(list[i - 1].id, state.tab);
}

function go(id, tab = "lesson") { location.hash = `#${id}/${tab}`; }

const trackModules = (t = state.track) => state.modules.filter(m => m.track === t);

function buildTrackTabs() {
  $("#track-tabs").innerHTML = state.tracks.map(t => `<button data-track="${t.id}">${t.emoji} ${t.title}</button>`).join("");
  $$("#track-tabs button").forEach(b => b.onclick = () => {
    const first = trackModules(b.dataset.track)[0];
    if (first) go(first.id, "lesson");
  });
  markTrack();
}

function markTrack() {
  $$("#track-tabs button").forEach(b => b.classList.toggle("active", b.dataset.track === state.track));
}

function setTrack(track) {
  if (track === state.track && $("#sidebar").children.length) { markTrack(); return; }
  state.track = track;
  localStorage.setItem("track", track);
  markTrack();
  buildSidebar();
  refreshOllama(true);
}

function route() {
  const [id, tab] = location.hash.slice(1).split("/");
  document.body.classList.toggle("lab-mode", id === "lab");
  if (id === "lab") {
    const lab = labState.list.find(l => l.id === tab);
    setTrack(lab ? lab.track : state.track);
    routeLab(tab);
    return;
  }
  const mod = state.modules.find(m => m.id === id) || trackModules()[0] || state.modules[0];
  setTrack(mod.track);
  state.current = mod.id;
  state.tab = ["lesson", "code", "play", "exercise"].includes(tab) ? tab : "lesson";
  $('#tabs button[data-tab="exercise"]').style.display = mod.has_exercise ? "" : "none";
  if (state.tab === "exercise" && !mod.has_exercise) state.tab = "lesson";
  const playBtn = $('#tabs button[data-tab="play"]');
  const hasPlay = !state.publicMode && (mod.can_run || mod.has_demo);
  playBtn.style.display = hasPlay ? "" : "none";
  playBtn.textContent = mod.can_run ? t("tab.playground") : t("tab.demo");
  if (state.tab === "play" && !hasPlay) state.tab = "lesson";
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
  $("#sidebar").innerHTML = trackModules().map(m =>
    `<a href="#${m.id}/lesson" data-id="${m.id}"><span class="num">${m.number}</span>${m.short}<span class="dot"></span></a>`).join("");
  buildLabSidebar();
}

let lastOllama = 0;
async function refreshOllama(force = false) {
  const pill = $("#ollama-pill");
  pill.style.display = state.track === "fastapi" || state.publicMode ? "none" : "";
  if (state.track === "fastapi" || state.publicMode || (!force && Date.now() - lastOllama < 10000)) return;
  lastOllama = Date.now();
  try {
    const o = await api("/api/ollama");
    pill.className = "pill " + (o.ready ? "on" : "off");
    pill.textContent = o.ready ? `🦙 ${o.chat_model} + ${o.embed_model}` : o.running ? t("ollama.partial") : t("ollama.off");
    pill.title = o.running ? t("ollama.models", { list: o.models.join(", ") }) : t("ollama.start_hint");
  } catch { pill.className = "pill off"; pill.textContent = "🦙 ?"; }
}

async function refreshStatus() {
  try { state.server = await api("/api/status"); } catch { return; }
  const pill = $("#srv-pill");
  pill.className = "pill " + (state.server.running ? "on" : "off");
  pill.textContent = state.server.running ? t("server.running", { module: state.server.module }) : t("server.stopped");
  $$("#sidebar a[data-id]").forEach(a => { $(".dot", a).textContent = a.dataset.id === state.server.module && state.server.running ? "🟢" : ""; });
  if (state.tab === "play") updateServerBar();
}

/* ---------------- lesson ---------------- */
async function renderLesson(mod) {
  const el = $("#lesson");
  el.innerHTML = `<p>${t("common.loading")}</p>`;
  try {
    const { html } = await api(`/api/modules/${mod.id}/lesson?lang=${state.lang}`);
    el.innerHTML = html;
  } catch (e) { el.innerHTML = `<p class="error">${e.message}</p>`; return; }
  await decorate(el);
  const list = trackModules(mod.track);
  const i = list.findIndex(m => m.id === mod.id);
  const nav = document.createElement("p");
  nav.style.cssText = "display:flex;justify-content:space-between;margin-top:40px";
  nav.innerHTML = `${i > 0 ? `<a href="#${list[i - 1].id}/lesson">← ${list[i - 1].short}</a>` : "<span></span>"}
    ${i < list.length - 1 ? `<a href="#${list[i + 1].id}/lesson">${list[i + 1].short} →</a>` : ""}`;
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
  el.innerHTML = `<p>${t("common.loading")}</p>`;
  let files;
  try { ({ files } = await api(`/api/modules/${mod.id}/code`)); } catch (e) { el.innerHTML = `<p class="error">${e.message}</p>`; return; }
  const names = Object.keys(files);
  if (!names.length) { el.innerHTML = `<p>${t("code.no_files")}</p>`; return; }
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

/* ---------------- demo (RAG / MCP modules run their demo.py) ---------------- */
function renderDemo(mod) {
  const el = $("#play");
  el.innerHTML = `<div class="srvbar"><button class="btn go" id="demo-run">${t("demo.run")}</button>
      <span class="explain">${t("demo.explain")}</span></div>
    <pre id="demo-out" class="demo-out">${t("demo.idle")}</pre><p id="demo-meta" class="explain"></p>`;
  $("#demo-run").onclick = async () => {
    const btn = $("#demo-run"), out = $("#demo-out");
    btn.disabled = true; out.textContent = t("demo.running");
    try {
      const r = await post(`/api/modules/${mod.id}/demo`);
      out.textContent = r.output || t("demo.no_output");
      $("#demo-meta").textContent = t("demo.meta", { code: r.exit_code, sec: r.seconds });
    } catch (e) { out.textContent = e.message; }
    btn.disabled = false;
  };
}

/* ---------------- playground ---------------- */
function renderPlay(mod) {
  const el = $("#play");
  if (!mod.can_run) { renderDemo(mod); return; }
  const presets = mod.presets.map((p, i) => `<button data-i="${i}"><span class="m ${p.method}">${p.method}</span>${p.label}</button>`).join("");
  el.innerHTML = `
    <div class="srvbar">
      <button class="btn go" id="start">${t("play.start")}</button>
      <button class="btn stop" id="stop">${t("common.stop")}</button>
      <span id="srv-msg" class="explain"></span>
      <div class="spacer"></div>
      <a id="docs-link" href="#" target="_blank">${t("play.docs")}</a>
    </div>
    <div class="play-grid">
      <div class="presets"><h4>${t("play.presets")}</h4>${presets || `<em>${t("play.no_presets")}</em>`}</div>
      <div>
        <div class="req">
          <select id="pm"><option>GET</option><option>POST</option><option>PUT</option><option>PATCH</option><option>DELETE</option></select>
          <input id="pp" value="/" spellcheck="false">
          <button class="btn send" id="send">${t("play.send")}</button>
        </div>
        <label class="l">${t("play.headers")}</label>
        <textarea id="ph" rows="2" placeholder='{"x-staff-key": "chai123"}'></textarea>
        <label class="l">${t("play.body")}</label>
        <textarea id="pb" rows="6" placeholder='{"item": "Masala Chai", "qty": 2}'></textarea>
        <div class="resp" id="resp"><span class="explain">${t("play.response_here")}</span></div>
      </div>
    </div>
    <details id="logbox"><summary>${t("play.log")}</summary><pre id="log">${t("common.empty")}</pre></details>`;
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
  msg.textContent = mine ? t("server.msg_running", { port: state.server.port }) : other ? t("server.msg_other", { module: state.server.module }) : t("server.msg_stopped");
}

async function startServer(mod) {
  const btn = $("#start"), msg = $("#srv-msg");
  btn.disabled = true; msg.textContent = t("server.starting");
  try { await post(`/api/run/${mod.id}`); await refreshStatus(); }
  catch (e) { msg.innerHTML = `<span class="error">${escapeHtml(e.message)}</span>`; }
  btn.disabled = false;
}
async function stopServer() { await post("/api/stop"); await refreshStatus(); }
async function loadLog() {
  if (!$("#logbox").open) return;
  const { log } = await api("/api/logs");
  $("#log").textContent = log || t("common.empty");
}

async function sendRequest() {
  const out = $("#resp");
  let headers = {};
  const ht = $("#ph").value.trim();
  if (ht) { try { headers = JSON.parse(ht); } catch { out.innerHTML = `<span class="error">${t("play.headers_invalid")}</span>`; return; } }
  const body = $("#pb").value.trim() || null;
  out.innerHTML = "⏳ …";
  try {
    const r = await post("/api/proxy", { method: $("#pm").value, path: $("#pp").value.trim(), headers, body });
    let text = r.text;
    try { text = JSON.stringify(JSON.parse(r.text), null, 2); } catch { /* not JSON */ }
    const cls = "s" + String(r.status)[0];
    out.innerHTML = `<div><span class="badge ${cls}">${r.status}</span><span class="explain">${statusHint(r.status)} · ${r.ms} ms</span></div><pre></pre>`;
    $("pre", out).textContent = text || t("common.empty_body");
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
    el.innerHTML = `<p>${t("common.loading")}</p>`;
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
  const isFunc = ex.data.kind === "func";
  const dataset = ex.data.data;
  let dataHtml = "";
  if (dataset) {
    const cols = Object.keys(dataset.rows[0]);
    const rows = dataset.rows.map(p => `<tr>${cols.map(c => `<td>${escapeHtml(String(p[c]))}</td>`).join("")}</tr>`).join("");
    dataHtml = `<details><summary>${t("ex.view_data", { title: escapeHtml(dataset.title) })}</summary>
      <div class="table-wrap"><table class="data"><thead><tr>${cols.map(c => `<th>${c}</th>`).join("")}</tr></thead><tbody>${rows}</tbody></table></div></details>`;
  }
  el.innerHTML = `
    <div class="ex-levels">${list.map((e, i) => {
      const done = localStorage.getItem(exKey("done", e.id)) ? "✅ " : "";
      return `<button class="${i === ex.idx ? "active" : ""}" data-i="${i}">${done}${escapeHtml(e.title)}</button>`;
    }).join("")}</div>
    <p class="ex-story">${mdLite(cur.story)}</p>
    <div class="ex-task"><b>${t("ex.task")}</b><ul>${cur.task.map(x => `<li>${mdLite(x)}</li>`).join("")}</ul></div>
    ${dataHtml}
    <label class="l">${t("ex.editor_label")}</label>
    <textarea id="ex-code" class="editor" rows="26" spellcheck="false" wrap="off"></textarea>
    <div class="ex-actions">
      <button class="btn send" id="ex-run">${t("ex.run")}</button>
      <button class="btn alt" id="ex-hint">${t("ex.hint")}</button>
      <button class="btn alt" id="ex-sol">${t("ex.solution")}</button>
      <button class="btn alt" id="ex-reset">${t("ex.reset")}</button>
    </div>
    <div id="ex-hints"></div>
    <div id="ex-solution"></div>
    <div class="try-box">
      <b>${t("ex.try_title")}</b>
      ${isFunc ? `<div class="explain">${t("ex.try_func_help")}</div>`
                : `<div class="explain">${t("ex.try_route_help")}</div>`}
      <textarea id="ex-try-lines" rows="4" spellcheck="false"></textarea>
      <button class="btn alt" id="ex-try">${t("ex.try_btn")}</button>
      <div id="ex-try-out"></div>
    </div>
    <div id="ex-results"></div>`;
  $("#ex-try-lines").value = cur.try_default || (isFunc ? "" : "GET /");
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
  if (state.publicMode) {
    $("#ex-run").disabled = $("#ex-try").disabled = true;
    $(".ex-actions", el).insertAdjacentHTML("afterend", localOnlyNote(t("public.what.tests")));
  }
  $("#ex-hint").onclick = () => showHint(cur);
  $("#ex-sol").onclick = () => showSolution(cur);
  $("#ex-reset").onclick = () => { if (confirm(t("ex.reset_confirm"))) { ed.value = cur.starter; ed.oninput(); $("#ex-results").innerHTML = ""; } };
}

function showHint(cur) {
  if (ex.hintsShown >= cur.hints.length) return;
  ex.hintsShown++;
  $("#ex-hints").innerHTML = `<div class="hint-box"><b>${t("ex.hints_title")}</b><ol>${cur.hints.slice(0, ex.hintsShown).map(h => `<li>${mdLite(h)}</li>`).join("")}</ol></div>`;
  $("#ex-hint").textContent = ex.hintsShown >= cur.hints.length ? t("ex.hints_all") : t("ex.hint_n", { n: ex.hintsShown, total: cur.hints.length });
}

async function showSolution(cur) {
  if (!confirm(t("ex.sol_confirm"))) return;
  const { code } = await api(`/api/modules/${ex.mid}/exercises/${cur.id}/solution`);
  const box = $("#ex-solution");
  box.innerHTML = `<div class="sol-box"><b>${t("ex.sol_title")}</b><pre><code class="language-python"></code></pre><button class="btn alt" id="ex-use-sol">${t("ex.use_solution")}</button></div>`;
  $("code", box).textContent = code;
  await decorate(box);
  $("#ex-use-sol").onclick = () => { const ed = $("#ex-code"); ed.value = code; ed.oninput(); };
}

async function runExercise() {
  const cur = ex.data.exercises[ex.idx], out = $("#ex-results"), btn = $("#ex-run");
  btn.disabled = true; out.innerHTML = t("ex.running_tests");
  try {
    const r = await post(`/api/modules/${ex.mid}/exercises/${cur.id}/run`, { code: $("#ex-code").value });
    ex.attempts++;
    if (r.error) { out.innerHTML = `<div class="res-box bad"><b>${t("ex.crashed")}</b><pre class="err"></pre></div>`; $(".err", out).textContent = r.error; }
    else {
      const items = r.results.map(t => `<li class="${t.ok ? "ok" : t.bonus ? "bonus" : "bad"}">
        <span>${t.ok ? "✅" : t.bonus ? "⭐" : "❌"}</span> <b>${escapeHtml(t.label)}</b>
        <code>${escapeHtml(t.summary)}</code>${t.ok ? "" : `<div class="why">${escapeHtml(t.detail)}</div>`}</li>`).join("");
      const head = r.all_passed
        ? `${t("ex.all_pass", { passed: r.passed, total: r.total })}${r.passed < r.total ? t("ex.bonus_left") : ""}`
        : t("ex.some_pass", { passed: r.passed, total: r.total });
      out.innerHTML = `<div class="res-box ${r.all_passed ? "good" : "bad"}"><h3>${head}</h3>
        ${r.server_error ? `<div class="why">${t("ex.your_error")} <code>${escapeHtml(r.server_error)}</code></div>` : ""}<ul class="tests">${items}</ul></div>`;
      if (r.all_passed) { localStorage.setItem(exKey("done", cur.id), "1"); markChip(); }
      else if (ex.attempts >= 2 && ex.hintsShown === 0) out.insertAdjacentHTML("beforeend", `<p class="explain">${t("ex.stuck")}</p>`);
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
    if (!m) throw new Error(t("try.bad_line", { line: raw }));
    let body = null;
    if (m[3].trim()) { try { body = JSON.parse(m[3]); } catch { throw new Error(t("try.bad_json", { text: m[3] })); } }
    steps.push({ method: m[1].toUpperCase(), path: m[2], body, headers });
  }
  return steps;
}

async function tryFunc() {
  const out = $("#ex-try-out");
  const lines = $("#ex-try-lines").value.split("\n").filter(l => l.trim() && !l.trim().startsWith("#"));
  if (!lines.length) { out.innerHTML = `<span class="error">${t("try.need_line")}</span>`; return; }
  out.innerHTML = "⏳ …";
  try {
    const r = await post("/api/exercises/try-func", { module: ex.mid, code: $("#ex-code").value, lines });
    if (r.error) { out.innerHTML = `<pre class="err"></pre>`; $(".err", out).textContent = r.error; return; }
    out.innerHTML = r.lines.map(() => `<div class="try-item"><code class="try-line"></code><pre class="try-pre"></pre></div>`).join("");
    $$(".try-item", out).forEach((box, i) => {
      const x = r.lines[i];
      $(".try-line", box).textContent = ">>> " + x.line;
      $(".try-pre", box).textContent = x.exception ? "❌ " + x.exception : ((x.stdout || "") + (x.repr !== null && x.repr !== undefined ? x.repr : "")) || t("common.nothing");
    });
  } catch (e) { out.innerHTML = `<span class="error">${escapeHtml(e.message)}</span>`; }
}

async function tryRoute() {
  if (ex.data.kind === "func") return tryFunc();
  const out = $("#ex-try-out");
  let steps;
  try { steps = parseTryLines($("#ex-try-lines").value); }
  catch (e) { out.innerHTML = `<span class="error">${escapeHtml(e.message)}</span>`; return; }
  if (!steps.length) { out.innerHTML = `<span class="error">${t("try.need_line_route")}</span>`; return; }
  out.innerHTML = "⏳ …";
  try {
    const r = await post("/api/exercises/try", { code: $("#ex-code").value, steps });
    if (r.error) { out.innerHTML = `<pre class="err"></pre>`; $(".err", out).textContent = r.error; return; }
    const texts = r.responses.map(x => { try { return JSON.stringify(JSON.parse(x.text), null, 2); } catch { return x.text || t("common.empty_body"); } });
    out.innerHTML = r.responses.map(x => `<div class="try-item"><div><code>${x.method} ${escapeHtml(x.path)}</code>
      <span class="badge s${String(x.status)[0]}">${x.status}</span><span class="explain">${statusHint(x.status)}${x.exception ? " · " + escapeHtml(x.exception) : ""}</span></div><pre class="try-pre"></pre></div>`).join("");
    $$(".try-pre", out).forEach((p, idx) => { p.textContent = texts[idx]; });
  } catch (e) { out.innerHTML = `<span class="error">${escapeHtml(e.message)}</span>`; }
}

$("#year").textContent = new Date().getFullYear();
init();
