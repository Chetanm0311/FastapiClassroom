/* ---------------- Micro Projects (Labs): web labs (preview) and MCP labs (inspector) ---------------- */
const labState = { list: [], id: null, data: null, files: {}, active: "main.py", hintsShown: 0, insp: null, trace: [] };
const labKey = (id, what) => `lab:${what}:${id}`;
const kindTitle = kind => (["backend", "frontend", "mcp", "code"].includes(kind) ? t("lab.kind." + kind) : kind);

async function loadLabs() {
  try { labState.list = await api("/api/labs"); } catch { labState.list = []; }
}

function buildLabSidebar() {
  const items = labState.list.filter(l => l.track === state.track).map(l => {
    const done = localStorage.getItem(labKey(l.id, "done")) ? "✅" : "";
    return `<a href="#lab/${l.id}" data-lab="${l.id}"><span class="num">${l.number}</span>${l.emoji} ${escapeHtml(l.short)}<span class="dot">${done}</span></a>`;
  }).join("");
  if (items) {
    $("#sidebar").insertAdjacentHTML("beforeend",
      `<a class="side-head" href="#lab/" data-lab-home="1">🧩 Micro Projects<span class="dot"></span></a>${items}`);
  }
}

async function routeLab(id) {
  $$("#sidebar a").forEach(a => a.classList.toggle("active", id ? a.dataset.lab === id : a.dataset.labHome === "1"));
  $$(".panel").forEach(p => p.classList.toggle("active", p.id === "lab"));
  window.scrollTo(0, 0);
  const el = $("#lab");
  if (!id) { renderLabHome(el); return; }
  el.innerHTML = `<p>${t("common.loading")}</p>`;
  try { labState.data = await api(`/api/labs/${id}`); }
  catch (e) { el.innerHTML = `<p class="error">${escapeHtml(e.message)}</p>`; return; }
  labState.id = id;
  drawLab(el);
}

function renderLabHome(el) {
  const track = state.tracks.find(t => t.id === state.track) || { title: "", emoji: "" };
  const cards = labState.list.filter(l => l.track === state.track).map(l => {
    const done = localStorage.getItem(labKey(l.id, "done")) ? " ✅" : "";
    return `<a class="lab-card" href="#lab/${l.id}"><div class="emoji">${l.emoji}</div>
      <b>${l.number}. ${escapeHtml(l.title)}${done}</b><span class="lvl ${l.level}">${l.level}</span></a>`;
  }).join("");
  const how = t(state.track === "mcp" ? "lab.how_mcp" : "lab.how_web");
  el.innerHTML = `<h1>🧩 ${track.emoji} ${escapeHtml(track.title)}: Micro Projects</h1>
    <p>${t("lab.home_intro", { how })}</p>
    ${state.publicMode ? localOnlyNote(t("public.what.labs")) : ""}
    <p class="explain">${t("lab.start_easy")}</p>
    <div class="lab-cards">${cards || `<p>${t("lab.no_projects")}</p>`}</div>`;
}

function drawLab(el) {
  const d = labState.data, id = d.id, isMcp = d.type === "mcp";
  labState.hintsShown = 0;
  labState.files = {};
  labState.insp = null;
  labState.trace = [];
  for (const f of d.file_order) labState.files[f] = localStorage.getItem(labKey(id, "code:" + f)) ?? d.starter[f];
  labState.active = d.file_order[0];
  const manualDone = JSON.parse(localStorage.getItem(labKey(id, "manual")) || "[]");

  const right = isMcp ? `
      <div class="lab-right">
        <div class="preview-bar">
          <span id="lab-status" class="explain">${t("lab.insp_off")}</span>
          <span class="spacer"></span>
          <button class="btn alt" id="lab-stop" style="display:none">${t("lab.disconnect")}</button>
        </div>
        <div id="insp" class="insp"><p class="explain" style="padding:12px">${t("lab.insp_intro")}</p></div>
        <pre id="lab-log" class="err" style="display:none"></pre>
        <div id="agent-box" class="agent-box">
          <b>${t("lab.agent_title")}</b> <span id="agent-note" class="explain"></span>
          <div class="row" style="margin-top:6px"><input id="agent-q" placeholder="${t("lab.agent_placeholder")}" autocomplete="off"><button class="btn alt" id="agent-ask" style="flex:0">${t("lab.agent_ask")}</button></div>
          <div id="agent-out"></div>
        </div>
        <h4 style="margin:12px 0 4px">${t("lab.trace_title")} <span class="explain">${t("lab.trace_sub")}</span></h4>
        <div id="trace" class="trace"><span class="explain">${t("lab.trace_empty")}</span></div>
      </div>` : `
      <div class="lab-right">
        <div class="preview-bar">
          <span id="lab-status" class="explain">${t("lab.preview_off")}</span>
          <span class="spacer"></span>
          <a id="lab-open" href="#" target="_blank" style="display:none">${t("lab.open_new")}</a>
          <a id="lab-docs" href="#" target="_blank" style="display:none">📘 /docs</a>
          <button class="btn alt" id="lab-stop" style="display:none">${t("common.stop")}</button>
        </div>
        <iframe id="lab-frame" title="preview"></iframe>
        <pre id="lab-log" class="err" style="display:none"></pre>
      </div>`;

  el.innerHTML = `
    <h1>${d.emoji} ${escapeHtml(d.title)} <span class="lvl ${d.level}">${d.level}</span></h1>
    <p class="ex-story">${mdLite(d.story)}</p>
    <div class="ex-task"><b>${t("ex.task")}</b><ul>${d.tasks.map(x => `<li>${mdLite(x)}</li>`).join("")}</ul>
      <b>${t(isMcp ? "lab.try_insp" : "lab.try_preview")}</b>
      <ul class="manual">${d.manual.map((m, i) => `<li><label><input type="checkbox" data-m="${i}" ${manualDone.includes(i) ? "checked" : ""}> ${escapeHtml(m)}</label></li>`).join("")}</ul>
    </div>
    <div class="lab-grid">
      <div class="lab-left">
        <div class="file-tabs">${d.file_order.map(f => `<button data-file="${f}">${f}</button>`).join("")}</div>
        <textarea id="lab-code" class="editor" rows="32" spellcheck="false" wrap="off"></textarea>
        <div class="ex-actions">
          <button class="btn go" id="lab-run">${t(isMcp ? "lab.connect" : "lab.run_preview")}</button>
          <button class="btn send" id="lab-check">${t("lab.check")}</button>
          <button class="btn alt" id="lab-hint">${t("ex.hint")}</button>
          <button class="btn alt" id="lab-sol">${t("ex.solution")}</button>
          <button class="btn alt" id="lab-reset">${t("ex.reset")}</button>
        </div>
        <p class="explain">${t("lab.foot", { action: t(isMcp ? "lab.action_connect" : "lab.action_run"), note: t(isMcp ? "lab.note_mcp" : "lab.note_web") })}</p>
      </div>
      ${right}
    </div>
    <div id="lab-hints"></div><div id="lab-solution"></div><div id="lab-results"></div>`;

  const ed = $("#lab-code", el);
  const sync = () => { labState.files[labState.active] = ed.value; localStorage.setItem(labKey(id, "code:" + labState.active), ed.value); };
  const openFile = name => {
    labState.active = name;
    ed.value = labState.files[name];
    $$(".file-tabs button", el).forEach(b => b.classList.toggle("active", b.dataset.file === name));
  };
  $$(".file-tabs button", el).forEach(b => b.onclick = () => openFile(b.dataset.file));
  openFile(labState.active);
  ed.oninput = sync;
  const start = isMcp ? mcpConnect : labRun;
  ed.onkeydown = e => {
    if (e.key === "Tab") { e.preventDefault(); ed.setRangeText("    ", ed.selectionStart, ed.selectionEnd, "end"); sync(); }
    if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) { e.preventDefault(); start(); }
  };
  $$(".manual input", el).forEach(cb => cb.onchange = () => {
    const ticked = $$(".manual input", el).filter(x => x.checked).map(x => +x.dataset.m);
    localStorage.setItem(labKey(id, "manual"), JSON.stringify(ticked));
  });
  $("#lab-run", el).onclick = start;
  $("#lab-check", el).onclick = labCheck;
  $("#lab-hint", el).onclick = labHint;
  $("#lab-sol", el).onclick = labSolution;
  $("#lab-stop", el).onclick = isMcp ? mcpDisconnect : labStop;
  $("#lab-reset", el).onclick = () => {
    if (!confirm(t("lab.reset_confirm"))) return;
    for (const f of d.file_order) { labState.files[f] = d.starter[f]; localStorage.removeItem(labKey(id, "code:" + f)); }
    openFile(labState.active);
    $("#lab-results").innerHTML = "";
  };
  if (state.publicMode) {
    $("#lab-run", el).disabled = $("#lab-check", el).disabled = true;
    $(".lab-left .ex-actions", el).insertAdjacentHTML("afterend", localOnlyNote(t(isMcp ? "public.what.mcp" : "public.what.web")));
    if (isMcp) { $("#agent-ask", el).disabled = true; $("#agent-note", el).textContent = t("lab.no_model_online"); }
    return;
  }
  if (!isMcp) labShowStatus(); else setupAgent();
}

/* ---------- web lab preview ---------- */
async function labShowStatus() {
  try {
    const s = await api("/api/labs/status");
    if (s.running && s.lab === labState.id) labPreviewOn(`http://127.0.0.1:${s.port}/`, false);
  } catch { /* ignore */ }
}

function labPreviewOn(url, reload = true) {
  const frame = $("#lab-frame");
  if (reload || !frame.src || frame.src === "about:blank" || frame.src === location.href) frame.src = url + "?t=" + Date.now();
  $("#lab-status").textContent = t("lab.running_at", { url });
  const open = $("#lab-open"), docs = $("#lab-docs");
  open.href = url; open.style.display = "";
  docs.href = url + "docs"; docs.style.display = "";
  $("#lab-stop").style.display = "";
}

async function labRun() {
  const btn = $("#lab-run"), log = $("#lab-log");
  btn.disabled = true; log.style.display = "none";
  $("#lab-status").textContent = t("lab.starting");
  try {
    const r = await post(`/api/labs/${labState.id}/run`, { files: labState.files });
    labPreviewOn(r.url);
  } catch (e) {
    $("#lab-status").textContent = t("lab.start_failed");
    log.style.display = ""; log.textContent = e.message;
  }
  btn.disabled = false;
}

async function labStop() {
  await post("/api/labs/stop");
  $("#lab-frame").src = "about:blank";
  $("#lab-status").textContent = t("lab.preview_off");
  for (const id of ["lab-open", "lab-docs", "lab-stop"]) $("#" + id).style.display = "none";
}

/* ---------- MCP inspector ---------- */
function exampleArgs(schema) {
  const out = {};
  for (const [k, p] of Object.entries((schema && schema.properties) || {})) {
    const t = p.type;
    out[k] = p.default !== undefined ? p.default : (t === "integer" || t === "number") ? 0 : t === "boolean" ? false : t === "array" ? [] : t === "object" ? {} : "";
  }
  return out;
}

function addTrace(entries) {
  labState.trace.push(...entries);
  const box = $("#trace");
  if (!box) return;
  box.innerHTML = labState.trace.map(t => {
    const m = t.message, up = t.dir.startsWith("client");
    const title = m.method ? `${m.method}${m.id !== undefined ? " #" + m.id : ""}` : ("id" in m ? `response #${m.id}${m.error ? " ❌ error" : ""}` : "⚠️ message");
    return `<details class="trace-item ${up ? "up" : "down"}"><summary><span class="dirbadge">${up ? "client → server" : "server → client"}</span> ${escapeHtml(title)}</summary><pre></pre></details>`;
  }).join("");
  $$(".trace-item pre", box).forEach((p, i) => { p.textContent = JSON.stringify(labState.trace[i].message, null, 2); });
  box.scrollTop = box.scrollHeight;
}

function schemaSummary(schema) {
  const props = Object.entries((schema && schema.properties) || {});
  if (!props.length) return `<span class='explain'>${t("lab.no_args")}</span>`;
  const req = (schema && schema.required) || [];
  return props.map(([k, p]) => `<code>${escapeHtml(k)}: ${escapeHtml(p.type || "any")}${req.includes(k) ? " *" : ""}</code>`).join(" ");
}

function renderInspector() {
  const i = labState.insp, box = $("#insp");
  const tools = i.tools.map((tool, n) => `<div class="tool-card"><b>🔧 ${escapeHtml(tool.name)}</b>
      <div class="explain">${escapeHtml(tool.description || t("lab.no_desc"))}</div>
      <div class="schema">${t("lab.arguments")} ${schemaSummary(tool.inputSchema)} <span class="explain">${t("lab.required_note")}</span></div>
      <textarea rows="3" spellcheck="false" data-args="${n}">${escapeHtml(JSON.stringify(exampleArgs(tool.inputSchema)))}</textarea>
      <button class="btn alt small" data-call="${n}">${t("lab.call")}</button><div class="result" data-result="t${n}"></div></div>`).join("");
  const resources = i.resources.map((r, n) => `<div class="tool-card"><b>📄 ${escapeHtml(r.name || r.uri)}</b> <code>${escapeHtml(r.uri)}</code>
      <div class="explain">${escapeHtml(r.description || "")}</div><button class="btn alt small" data-read="${escapeHtml(r.uri)}" data-rid="r${n}">${t("lab.read")}</button>
      <div class="result" data-result="r${n}"></div></div>`).join("");
  const templates = i.templates.map((tpl, n) => `<div class="tool-card"><b>🧩 ${escapeHtml(tpl.name || tpl.uriTemplate)}</b> <code>${escapeHtml(tpl.uriTemplate)}</code>
      <div class="explain">${escapeHtml(tpl.description || "")} ${t("lab.tpl_note")}</div>
      <input data-uri="${n}" value="${escapeHtml(tpl.uriTemplate)}" spellcheck="false"><button class="btn alt small" data-readtpl="${n}">${t("lab.read")}</button>
      <div class="result" data-result="x${n}"></div></div>`).join("");
  const prompts = i.prompts.map((p, n) => {
    const args = Object.fromEntries((p.arguments || []).map(a => [a.name, ""]));
    return `<div class="tool-card"><b>💬 ${escapeHtml(p.name)}</b><div class="explain">${escapeHtml(p.description || "")}</div>
      <textarea rows="2" spellcheck="false" data-pargs="${n}">${escapeHtml(JSON.stringify(args))}</textarea>
      <button class="btn alt small" data-prompt="${n}">${t("lab.get")}</button><div class="result" data-result="p${n}"></div></div>`;
  }).join("");
  const section = (title, body, empty) => `<h4>${title}</h4>${body || `<p class="explain">${empty}</p>`}`;
  const serverName = (i.server.serverInfo && i.server.serverInfo.name) || "server";
  box.innerHTML = `<div class="insp-head">${t("lab.connected_head")} <b>${escapeHtml(serverName)}</b> · protocol ${escapeHtml(i.server.protocolVersion || "")}</div>
    ${section("🔧 Tools (" + i.tools.length + ")", tools, t("lab.no_tools"))}
    ${section("📄 Resources (" + (i.resources.length + i.templates.length) + ")", resources + templates, t("lab.no_resources"))}
    ${section("💬 Prompts (" + i.prompts.length + ")", prompts, t("lab.no_prompts"))}`;

  const show = (key, reply) => {
    const slot = $(`[data-result="${key}"]`, box);
    if (!slot) return;
    if (reply.error) { slot.innerHTML = `<div class="res bad"><b>JSON-RPC error</b><pre></pre></div>`; $("pre", slot).textContent = JSON.stringify(reply.error, null, 2); return; }
    const r = reply.result || {};
    let text = "";
    if (r.content) text = r.content.map(c => c.text ?? JSON.stringify(c)).join("\n");
    else if (r.contents) text = r.contents.map(c => c.text ?? JSON.stringify(c)).join("\n");
    else if (r.messages) text = r.messages.map(m => `[${m.role}] ${m.content && m.content.text}`).join("\n");
    else text = JSON.stringify(r, null, 2);
    const extra = r.structuredContent ? "\nstructuredContent: " + JSON.stringify(r.structuredContent) : "";
    slot.innerHTML = `<div class="res ${r.isError ? "bad" : "good"}"><b>${r.isError ? "❌ isError: true" : "✅ result"}</b><pre></pre></div>`;
    $("pre", slot).textContent = text + extra;
  };
  const send = async (method, params, key) => {
    try {
      const r = await post("/api/labs/mcp/request", { method, params });
      addTrace(r.trace);
      show(key, r.reply);
    } catch (e) { const slot = $(`[data-result="${key}"]`, box); if (slot) slot.innerHTML = `<span class="error">${escapeHtml(e.message)}</span>`; }
  };
  $$("[data-call]", box).forEach(b => b.onclick = () => {
    const n = +b.dataset.call;
    let args;
    try { args = JSON.parse($(`[data-args="${n}"]`, box).value || "{}"); } catch { $(`[data-result="t${n}"]`, box).innerHTML = `<span class="error">${t("lab.args_invalid")}</span>`; return; }
    send("tools/call", { name: i.tools[n].name, arguments: args }, "t" + n);
  });
  $$("[data-read]", box).forEach(b => b.onclick = () => send("resources/read", { uri: b.dataset.read }, b.dataset.rid));
  $$("[data-readtpl]", box).forEach(b => b.onclick = () => send("resources/read", { uri: $(`[data-uri="${b.dataset.readtpl}"]`, box).value }, "x" + b.dataset.readtpl));
  $$("[data-prompt]", box).forEach(b => b.onclick = () => {
    const n = +b.dataset.prompt;
    let args;
    try { args = JSON.parse($(`[data-pargs="${n}"]`, box).value || "{}"); } catch { $(`[data-result="p${n}"]`, box).innerHTML = `<span class="error">${t("lab.args_invalid")}</span>`; return; }
    send("prompts/get", { name: i.prompts[n].name, arguments: args }, "p" + n);
  });
}

async function mcpConnect() {
  const btn = $("#lab-run"), log = $("#lab-log");
  btn.disabled = true; log.style.display = "none";
  $("#lab-status").textContent = t("lab.starting");
  labState.trace = [];
  $("#trace").innerHTML = "";
  try {
    const r = await post(`/api/labs/${labState.id}/mcp/start`, { files: labState.files });
    labState.insp = r;
    addTrace(r.trace);
    renderInspector();
    $("#lab-status").textContent = t("lab.connected");
    $("#lab-stop").style.display = "";
  } catch (e) {
    $("#insp").innerHTML = "";
    $("#lab-status").textContent = t("lab.start_failed");
    log.style.display = ""; log.textContent = e.message;
  }
  btn.disabled = false;
}

async function mcpDisconnect() {
  await post("/api/labs/mcp/stop");
  labState.insp = null;
  $("#insp").innerHTML = `<p class="explain" style="padding:12px">${t("lab.disconnected")}</p>`;
  $("#lab-status").textContent = t("lab.insp_off");
  $("#lab-stop").style.display = "none";
}

/* ---------- shared: hints, solution, check ---------- */
function labHint() {
  const hints = labState.data.hints;
  if (labState.hintsShown >= hints.length) return;
  labState.hintsShown++;
  $("#lab-hints").innerHTML = `<div class="hint-box"><b>${t("ex.hints_title")}</b><ol>${hints.slice(0, labState.hintsShown).map(h => `<li>${mdLite(h)}</li>`).join("")}</ol></div>`;
  $("#lab-hint").textContent = labState.hintsShown >= hints.length ? t("ex.hints_all") : t("ex.hint_n", { n: labState.hintsShown, total: hints.length });
}

async function labSolution() {
  if (!confirm(t("ex.sol_confirm"))) return;
  const { files } = await api(`/api/labs/${labState.id}/solution`);
  const names = Object.keys(files);
  const lang = f => (f.endsWith(".py") ? "python" : f.endsWith(".js") ? "javascript" : "html");
  const box = $("#lab-solution");
  box.innerHTML = `<div class="sol-box"><b>${t("ex.sol_title")}</b>${names.map(f => `<h4>${f}</h4><pre><code class="language-${lang(f)}"></code></pre>`).join("")}
    <button class="btn alt" id="lab-use-sol">${t(names.length > 1 ? "ex.use_solution_all" : "ex.use_solution")}</button></div>`;
  $$("code", box).forEach((c, i) => { c.textContent = files[names[i]]; });
  await decorate(box);
  $("#lab-use-sol").onclick = () => {
    for (const f of names) { labState.files[f] = files[f]; localStorage.setItem(labKey(labState.id, "code:" + f), files[f]); }
    $("#lab-code").value = labState.files[labState.active];
  };
}

async function labCheck() {
  const out = $("#lab-results"), btn = $("#lab-check");
  btn.disabled = true; out.innerHTML = t("lab.running_checks");
  try {
    const r = await post(`/api/labs/${labState.id}/check`, { files: labState.files });
    if (r.error) {
      out.innerHTML = `<div class="res-box bad"><b>${t("ex.crashed")}</b><pre class="err"></pre></div>`;
      $(".err", out).textContent = r.error;
    } else {
      const kinds = [...new Set(r.results.map(x => x.kind))];
      const group = kind => {
        const rows = r.results.filter(x => x.kind === kind);
        const good = rows.filter(x => x.ok).length;
        return `<h4>${kindTitle(kind)} <span class="badge ${good === rows.length ? "s2" : "s4"}">${good}/${rows.length}</span></h4><ul class="tests">${rows.map(t => `<li class="${t.ok ? "ok" : "bad"}">
          <span>${t.ok ? "✅" : "❌"}</span> <b>${escapeHtml(t.label)}</b> <code>${escapeHtml(t.summary)}</code>${t.ok ? "" : `<div class="why">${escapeHtml(t.detail)}</div>`}</li>`).join("")}</ul>`;
      };
      const where = t(labState.data.type === "mcp" ? "lab.where_mcp" : "lab.where_web");
      const head = r.all_passed ? t("lab.all_pass", { where }) : t("lab.some_pass", { passed: r.passed, total: r.total });
      out.innerHTML = `<div class="res-box ${r.all_passed ? "good" : "bad"}"><h3>${head}</h3>
        ${r.server_error ? `<div class="why">${t("lab.backend_error")} <code>${escapeHtml(r.server_error)}</code></div>` : ""}
        ${kinds.map(group).join("")}</div>`;
      if (r.all_passed) {
        localStorage.setItem(labKey(labState.id, "done"), "1");
        const dot = $(`#sidebar a[data-lab="${labState.id}"] .dot`);
        if (dot) dot.textContent = "✅";
      }
    }
  } catch (e) { out.innerHTML = `<span class="error">${escapeHtml(e.message)}</span>`; }
  btn.disabled = false;
}

/* ---------- ask the LOCAL model (Ollama) to use the student's MCP server ---------- */
async function setupAgent() {
  const note = $("#agent-note"), btn = $("#agent-ask");
  let info = { can_chat: false };
  try { info = await api("/api/ollama"); } catch { /* keep default */ }
  note.textContent = info.can_chat ? `🦙 ${info.chat_model}` : t("lab.agent_offline");
  btn.disabled = !info.can_chat;
  btn.onclick = agentAsk;
  $("#agent-q").addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); agentAsk(); } });
}

async function agentAsk() {
  const q = $("#agent-q").value.trim(), out = $("#agent-out"), btn = $("#agent-ask");
  if (!q) return;
  if (!labState.insp) { out.innerHTML = `<span class="error">${t("lab.connect_first")}</span>`; return; }
  btn.disabled = true;
  out.innerHTML = t("lab.agent_thinking");
  try {
    const r = await post("/api/labs/mcp/agent", { question: q });
    addTrace(r.trace);
    const steps = r.steps.map(s => `<div class="agent-step"><b>🔧 ${escapeHtml(s.tool)}</b>(<code>${escapeHtml(JSON.stringify(s.arguments))}</code>)
      → ${s.is_error ? "❌ isError" : "📥"} <code>${escapeHtml(s.result.slice(0, 160))}</code></div>`).join("");
    out.innerHTML = `${steps || `<div class="explain">${t("lab.agent_no_tool")}</div>`}<div class="agent-final">🤖 ${escapeHtml(r.final)}</div>`;
  } catch (e) { out.innerHTML = `<span class="error">${escapeHtml(e.message)}</span>`; }
  btn.disabled = false;
}
