/* ---------------- Micro Projects (Labs): edit backend + frontend, preview live ---------------- */
const labState = { list: [], id: null, data: null, files: {}, active: "main.py", hintsShown: 0 };
const labKey = (id, what) => `lab:${what}:${id}`;

async function buildLabSidebar() {
  try { labState.list = await api("/api/labs"); } catch { return; }
  const items = labState.list.map(l => {
    const done = localStorage.getItem(labKey(l.id, "done")) ? "✅" : "";
    return `<a href="#lab/${l.id}" data-lab="${l.id}"><span class="num">${l.number}</span>${l.emoji} ${escapeHtml(l.short)}<span class="dot">${done}</span></a>`;
  }).join("");
  $("#sidebar").insertAdjacentHTML("beforeend",
    `<a class="side-head" href="#lab/" data-lab-home="1">🧩 Micro Projects<span class="dot"></span></a>${items}`);
}

async function routeLab(id) {
  $$("#sidebar a").forEach(a => a.classList.toggle("active", id ? a.dataset.lab === id : a.dataset.labHome === "1"));
  $$(".panel").forEach(p => p.classList.toggle("active", p.id === "lab"));
  window.scrollTo(0, 0);
  const el = $("#lab");
  if (!id) { renderLabHome(el); return; }
  el.innerHTML = "<p>Load ho raha hai…</p>";
  try { labState.data = await api(`/api/labs/${id}`); }
  catch (e) { el.innerHTML = `<p class="error">${escapeHtml(e.message)}</p>`; return; }
  labState.id = id;
  drawLab(el);
}

function renderLabHome(el) {
  const cards = labState.list.map(l => {
    const done = localStorage.getItem(labKey(l.id, "done")) ? " ✅" : "";
    return `<a class="lab-card" href="#lab/${l.id}"><div class="emoji">${l.emoji}</div>
      <b>${l.number}. ${escapeHtml(l.title)}${done}</b><span class="lvl ${l.level}">${l.level}</span></a>`;
  }).join("");
  el.innerHTML = `<h1>🧩 Micro Projects</h1>
    <p>Chhote <b>full-stack</b> projects: <b>backend (Python / FastAPI)</b> aur <b>frontend (HTML + JS)</b> dono tumhare editor mein hain.
    Code badlo, <b>▶ Run &amp; Preview</b> dabao aur apna app saamne chalta dekho. <b>✅ Check</b> se auto-tests chalte hain.</p>
    <p class="explain">Easy se shuru karo. Har project mein starter code ke andar <code>🎯 TODO</code> likhe hain: wahi tumhe poore karne hain.</p>
    <div class="lab-cards">${cards}</div>`;
}

function drawLab(el) {
  const d = labState.data, id = d.id;
  labState.hintsShown = 0;
  labState.files = {};
  for (const f of d.file_order) labState.files[f] = localStorage.getItem(labKey(id, "code:" + f)) ?? d.starter[f];
  labState.active = d.file_order[0];
  const manualDone = JSON.parse(localStorage.getItem(labKey(id, "manual")) || "[]");

  el.innerHTML = `
    <h1>${d.emoji} ${escapeHtml(d.title)} <span class="lvl ${d.level}">${d.level}</span></h1>
    <p class="ex-story">${mdLite(d.story)}</p>
    <div class="ex-task"><b>🎯 Tumhara kaam:</b><ul>${d.tasks.map(t => `<li>${mdLite(t)}</li>`).join("")}</ul>
      <b>🖱️ Preview mein khud try karo:</b>
      <ul class="manual">${d.manual.map((m, i) => `<li><label><input type="checkbox" data-m="${i}" ${manualDone.includes(i) ? "checked" : ""}> ${escapeHtml(m)}</label></li>`).join("")}</ul>
    </div>
    <div class="lab-grid">
      <div class="lab-left">
        <div class="file-tabs">${d.file_order.map(f => `<button data-file="${f}">${f}</button>`).join("")}</div>
        <textarea id="lab-code" class="editor" rows="32" spellcheck="false" wrap="off"></textarea>
        <div class="ex-actions">
          <button class="btn go" id="lab-run">▶ Run &amp; Preview</button>
          <button class="btn send" id="lab-check">✅ Check</button>
          <button class="btn alt" id="lab-hint">💡 Hint</button>
          <button class="btn alt" id="lab-sol">👀 Solution</button>
          <button class="btn alt" id="lab-reset">↺ Reset</button>
        </div>
        <p class="explain">Tab = 4 spaces · Cmd/Ctrl + Enter = Run · Run karne par server dobara start hota hai, to data (memory) saaf ho jata hai.</p>
      </div>
      <div class="lab-right">
        <div class="preview-bar">
          <span id="lab-status" class="explain">Preview abhi band hai. ▶ Run dabao.</span>
          <span class="spacer"></span>
          <a id="lab-open" href="#" target="_blank" style="display:none">↗ Naye tab mein</a>
          <a id="lab-docs" href="#" target="_blank" style="display:none">📘 /docs</a>
          <button class="btn alt" id="lab-stop" style="display:none">■ Stop</button>
        </div>
        <iframe id="lab-frame" title="preview"></iframe>
        <pre id="lab-log" class="err" style="display:none"></pre>
      </div>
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
  ed.onkeydown = e => {
    if (e.key === "Tab") { e.preventDefault(); ed.setRangeText("    ", ed.selectionStart, ed.selectionEnd, "end"); sync(); }
    if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) { e.preventDefault(); labRun(); }
  };
  $$(".manual input", el).forEach(cb => cb.onchange = () => {
    const ticked = $$(".manual input", el).filter(x => x.checked).map(x => +x.dataset.m);
    localStorage.setItem(labKey(id, "manual"), JSON.stringify(ticked));
  });
  $("#lab-run", el).onclick = labRun;
  $("#lab-check", el).onclick = labCheck;
  $("#lab-hint", el).onclick = labHint;
  $("#lab-sol", el).onclick = labSolution;
  $("#lab-stop", el).onclick = labStop;
  $("#lab-reset", el).onclick = () => {
    if (!confirm("Teeno files starter par wapas jayengi. Tumhara code mit jayega. Pakka?")) return;
    for (const f of d.file_order) { labState.files[f] = d.starter[f]; localStorage.removeItem(labKey(id, "code:" + f)); }
    openFile(labState.active);
    $("#lab-results").innerHTML = "";
  };
  labShowStatus();
}

async function labShowStatus() {
  // If this project's preview is already running (e.g. you switched tabs), show it again.
  try {
    const s = await api("/api/labs/status");
    if (s.running && s.lab === labState.id) labPreviewOn(`http://127.0.0.1:${s.port}/`, false);
  } catch { /* ignore */ }
}

function labPreviewOn(url, reload = true) {
  const frame = $("#lab-frame");
  if (reload || !frame.src || frame.src === "about:blank" || frame.src === location.href) frame.src = url + "?t=" + Date.now();
  $("#lab-status").textContent = `🟢 Chal raha hai: ${url}`;
  const open = $("#lab-open"), docs = $("#lab-docs");
  open.href = url; open.style.display = "";
  docs.href = url + "docs"; docs.style.display = "";
  $("#lab-stop").style.display = "";
}

async function labRun() {
  const btn = $("#lab-run"), log = $("#lab-log");
  btn.disabled = true; log.style.display = "none";
  $("#lab-status").textContent = "⏳ Server start ho raha hai…";
  try {
    const r = await post(`/api/labs/${labState.id}/run`, { files: labState.files });
    labPreviewOn(r.url);
  } catch (e) {
    $("#lab-status").textContent = "❌ Server start nahi hua: code mein error hai";
    log.style.display = ""; log.textContent = e.message;
  }
  btn.disabled = false;
}

async function labStop() {
  await post("/api/labs/stop");
  $("#lab-frame").src = "about:blank";
  $("#lab-status").textContent = "Preview band hai. ▶ Run dabao.";
  for (const id of ["lab-open", "lab-docs", "lab-stop"]) $("#" + id).style.display = "none";
}

function labHint() {
  const hints = labState.data.hints;
  if (labState.hintsShown >= hints.length) return;
  labState.hintsShown++;
  $("#lab-hints").innerHTML = `<div class="hint-box"><b>💡 Hints</b><ol>${hints.slice(0, labState.hintsShown).map(h => `<li>${mdLite(h)}</li>`).join("")}</ol></div>`;
  $("#lab-hint").textContent = labState.hintsShown >= hints.length ? "💡 Saare hints dikh gaye" : `💡 Hint (${labState.hintsShown}/${hints.length})`;
}

async function labSolution() {
  if (!confirm("Solution dekhne se pehle: kya tumne khud try kiya? Phir bhi dekhna hai?")) return;
  const { files } = await api(`/api/labs/${labState.id}/solution`);
  const box = $("#lab-solution");
  box.innerHTML = `<div class="sol-box"><b>👀 Solution</b>${Object.keys(files).map(f => `<h4>${f}</h4><pre><code class="language-${f.endsWith(".py") ? "python" : f.endsWith(".js") ? "javascript" : "html"}"></code></pre>`).join("")}
    <button class="btn alt" id="lab-use-sol">Teeno files editor mein daalo</button></div>`;
  $$("code", box).forEach((c, i) => { c.textContent = files[Object.keys(files)[i]]; });
  await decorate(box);
  $("#lab-use-sol").onclick = () => {
    for (const f of Object.keys(files)) { labState.files[f] = files[f]; localStorage.setItem(labKey(labState.id, "code:" + f), files[f]); }
    $("#lab-code").value = labState.files[labState.active];
  };
}

async function labCheck() {
  const out = $("#lab-results"), btn = $("#lab-check");
  btn.disabled = true; out.innerHTML = "⏳ Checks chal rahe hain…";
  try {
    const r = await post(`/api/labs/${labState.id}/check`, { files: labState.files });
    if (r.error) {
      out.innerHTML = `<div class="res-box bad"><b>💥 Backend code chala hi nahi</b><pre class="err"></pre></div>`;
      $(".err", out).textContent = r.error;
    } else {
      const group = (kind, title) => {
        const rows = r.results.filter(x => x.kind === kind);
        const good = rows.filter(x => x.ok).length;
        return `<h4>${title} <span class="badge ${good === rows.length ? "s2" : "s4"}">${good}/${rows.length}</span></h4><ul class="tests">${rows.map(t => `<li class="${t.ok ? "ok" : "bad"}">
          <span>${t.ok ? "✅" : "❌"}</span> <b>${escapeHtml(t.label)}</b> <code>${escapeHtml(t.summary)}</code>${t.ok ? "" : `<div class="why">${escapeHtml(t.detail)}</div>`}</li>`).join("")}</ul>`;
      };
      const head = r.all_passed
        ? "🎉 Shabash! Saare checks pass. Ab preview mein upar wali checklist khud try karo."
        : `${r.passed}/${r.total} checks pass. Thoda aur!`;
      out.innerHTML = `<div class="res-box ${r.all_passed ? "good" : "bad"}"><h3>${head}</h3>
        ${r.server_error ? `<div class="why">💥 Tumhare backend mein error: <code>${escapeHtml(r.server_error)}</code></div>` : ""}
        ${group("backend", "🐍 Backend tests")}${group("frontend", "🎨 Frontend checks")}</div>`;
      if (r.all_passed) {
        localStorage.setItem(labKey(labState.id, "done"), "1");
        const dot = $(`#sidebar a[data-lab="${labState.id}"] .dot`);
        if (dot) dot.textContent = "✅";
      }
    }
  } catch (e) { out.innerHTML = `<span class="error">${escapeHtml(e.message)}</span>`; }
  btn.disabled = false;
}
