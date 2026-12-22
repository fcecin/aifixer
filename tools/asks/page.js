"use strict";
const $ = id => document.getElementById(id);
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
let asks = [], current = null, shown = "", drawn = "", undoable = null, busy = false, down = false, agentName = "Agent", pageTitle = "", repoPath = "";

const open = () => asks.filter(a => a.state === "open");
const labelOf = a => a.state === "discuss" || a.choice === "discuss"
  ? "Discuss in terminal"
  : (a.options.find(o => o[0] === a.choice) || [0, "No ruling"])[1];

async function get(url) {
  const r = await fetch(url);
  const v = await r.json();
  if (!r.ok) throw new Error(v.error || r.status);
  return v;
}
async function post(url, data) {
  const r = await fetch(url, { method: "POST", headers: { "X-Asks": "1", "Content-Type": "application/json" }, body: JSON.stringify(data) });
  const v = await r.json();
  if (!r.ok) throw new Error(v.error || r.status);
  return v;
}

function toast(text, id) {
  undoable = id || null;
  const t = $("toast");
  t.firstElementChild.textContent = text;
  t.lastElementChild.hidden = !id;
  t.hidden = false;
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => { t.hidden = true; }, 9000);
}

function railItem(a, sub) {
  const li = el("li"), b = el("button", "", a.title);
  if (sub) b.append(el("small", "", sub));
  if (a.id === current) b.setAttribute("aria-current", "true");
  b.onclick = () => select(a.id);
  li.append(b);
  return li;
}

function drawRail(status) {
  const w = open();
  $("context").hidden = !(pageTitle || repoPath);
  $("project").textContent = pageTitle;
  $("repo").textContent = repoPath;
  $("repo").title = repoPath;
  $("count").textContent = w.length === 1 ? "1 ask is waiting" : w.length ? `${w.length} asks are waiting` : "No ask is waiting";
  const baseTitle = pageTitle ? `${pageTitle} · Asks` : "Asks";
  document.title = w.length ? `(${w.length}) ${baseTitle}` : baseTitle;
  $("queue").replaceChildren(...w.map(a => railItem(a)));
  const past = asks.filter(a => a.state !== "open").sort((x, y) => (y.answered || "").localeCompare(x.answered || ""));
  $("past").hidden = !past.length;
  $("past").firstElementChild.textContent = `Ruled (${past.length})`;
  $("ruled").replaceChildren(...past.map(a => railItem(a, labelOf(a) + (a.outcome ? `. ${a.outcome}` : a.state === "discuss" ? ". Waiting in terminal." : a.state === "answered" ? ". I did not get to it yet." : ""))));
  $("status").textContent = status;
}

function drawTrays(a) {
  const show = a && a.state !== "done";
  $("trays").hidden = !show;
  if (!show) return;
  const count = k => asks.filter(x => x.choice === k).length;
  const trays = a.options.map((o, i) => {
    const b = el("button", "tray");
    b.style.setProperty("--c", `var(--t${i % 6})`);
    b.style.setProperty("--n", Math.min(count(o[0]), 12));
    b.dataset.key = o[0];
    const lip = el("span", "lip"), name = el("strong", "", o[1]);
    name.append(el("kbd", "", i + 1));
    lip.append(name);
    if (o[0] === a.pick) lip.append(el("span", "pick", "I would pick this."));
    lip.append(el("span", "effect", o[2]));
    b.append(el("span", "stack"), lip);
    b.onclick = () => answer(o[0]);
    return b;
  });
  const term = el("button", "tray tray-terminal");
  term.style.setProperty("--c", "var(--quiet)");
  term.style.setProperty("--n", Math.min(asks.filter(x => x.state === "discuss").length, 12));
  term.dataset.key = "discuss";
  const tlip = el("span", "lip"), tname = el("strong", "", "Discuss in terminal");
  tname.append(el("kbd", "", "t"));
  tlip.append(tname);
  tlip.append(el("span", "effect", "Leave the web queue and address this in the terminal."));
  term.append(el("span", "stack"), tlip);
  term.onclick = () => discussInTerminal();
  trays.push(term);
  $("tray-row").replaceChildren(...trays);
}

function drawSheet(a) {
  $("sheet").hidden = !a;
  $("empty").hidden = !!a;
  if (!a) {
    $("empty").textContent = down ? `The asks server stopped. Tell ${agentName} in the terminal to start it again.` : "Nothing needs a ruling now. A new ask shows up here by itself.";
    return;
  }
  $("title").textContent = a.title;
  $("body").innerHTML = a.body_html;
  $("thread").replaceChildren(...(a.thread || []).map(t => {
    const d = el("div", t.who);
    d.append(el("b", "", t.who === "you" ? "You" : agentName));
    const p = el("div"); p.innerHTML = t.html; d.append(p);
    return d;
  }));
  $("show-diff").hidden = !(a.commit || a.patch);
  $("show-report").hidden = !a.report;
}

// A note belongs to one ask, so each change of the current ask must go through here.
function show(id) {
  current = id;
  $("note").value = ""; sizeNote();
  $("bench").scrollTop = 0;
  $("sheet").classList.remove("filed");
}

function select(id) {
  if (id !== current) show(id);
  draw(true);
}

let status = "";
function draw(force) {
  const next = (open()[0] || {}).id || null;
  if (next !== current && !asks.some(a => a.id === current)) show(next);
  const a = asks.find(x => x.id === current);
  // The drawers show one version of one ask. `add --again` makes a new version, with a new `asked` time.
  const version = a ? `${a.id} ${a.asked}` : "";
  if (version !== shown) {
    shown = version;
    for (const kind of ["diff", "report"]) { $(kind).hidden = true; $(`show-${kind}`).setAttribute("aria-expanded", "false"); }
  }
  const key = JSON.stringify([asks, current, status, down, agentName, pageTitle, repoPath]);
  if (!force && key === drawn) return;
  drawn = key;
  drawRail(status); drawSheet(a); drawTrays(a);
}

async function refresh() {
  try {
    const v = await get("/api/asks");
    down = false; asks = v.asks; status = v.status; agentName = v.agent_name || "Agent";
    pageTitle = v.title || ""; repoPath = v.repo || "";
  } catch (e) { down = true; if (!asks.length) current = null; }
  if (!busy) draw();
}

async function answer(choice) {
  const a = asks.find(x => x.id === current);
  if (!a || a.state === "done" || busy) return;
  busy = true;
  try {
    await post("/api/answer", { id: a.id, choice, note: $("note").value });
    const tray = document.querySelector(`.tray[data-key="${CSS.escape(choice)}"]`), s = $("sheet");
    if (tray) {
      const r = tray.getBoundingClientRect(), q = s.getBoundingClientRect();
      s.style.setProperty("--dx", `${r.left + r.width / 2 - q.left - q.width / 2}px`);
      s.style.setProperty("--dy", `${r.top - q.bottom}px`);
      s.classList.add("filed"); tray.classList.add("drop");
      if (!matchMedia("(prefers-reduced-motion: reduce)").matches) await new Promise(r => setTimeout(r, 250));
    }
    a.state = "answered"; a.choice = choice;
    toast(`${labelOf(a)}.`, a.id);
    await refresh();
    busy = false;
    show((open()[0] || {}).id || null);
    draw(true);
  } catch (e) { toast(e.message); }
  busy = false;
}

async function discussInTerminal() {
  const a = asks.find(x => x.id === current);
  if (!a || a.state === "done" || busy) return;
  busy = true;
  try {
    await post("/api/discuss", { id: a.id, note: $("note").value });
    const tray = document.querySelector(`.tray[data-key="discuss"]`), s = $("sheet");
    if (tray) {
      const r = tray.getBoundingClientRect(), q = s.getBoundingClientRect();
      s.style.setProperty("--dx", `${r.left + r.width / 2 - q.left - q.width / 2}px`);
      s.style.setProperty("--dy", `${r.top - q.bottom}px`);
      s.classList.add("filed"); tray.classList.add("drop");
      if (!matchMedia("(prefers-reduced-motion: reduce)").matches) await new Promise(r => setTimeout(r, 250));
    }
    a.state = "discuss"; a.choice = "discuss";
    toast("Sent to terminal.", a.id);
    await refresh();
    busy = false;
    show((open()[0] || {}).id || null);
    draw(true);
  } catch (e) { toast(e.message); }
  busy = false;
}

async function toggle(kind) {
  const box = $(kind), b = $(`show-${kind}`), id = current;
  if (b.hidden || !id) return;
  if (!box.hidden) { box.hidden = true; b.setAttribute("aria-expanded", "false"); return; }
  try {
    const v = await get(`/api/${kind}?id=${encodeURIComponent(id)}`);
    if (id !== current) return;
    if (kind === "report") box.innerHTML = v.html;
    else box.replaceChildren(...v.map(f => {
      const d = el("details"), s = el("summary", "", f.name), p = el("pre");
      d.open = !f.name.startsWith("tests/");
      s.append(el("span", "", `${f.add} added, ${f.del} removed`));
      for (const line of f.lines) p.append(el("div", line[0] === "+" ? "add" : line[0] === "-" ? "del" : line.startsWith("@@") ? "hunk" : "", line || " "));
      d.append(s, p);
      return d;
    }));
    box.hidden = false; b.setAttribute("aria-expanded", "true");
  } catch (e) { toast(e.message); }
}

function sizeNote() {
  const n = $("note");
  n.style.height = "auto"; n.style.height = n.scrollHeight + 2 + "px";
  $("send-note").hidden = !n.value.trim();
}
$("note").oninput = sizeNote;
$("send-note").onclick = async () => {
  try { await post("/api/note", { id: current, note: $("note").value }); $("note").value = ""; sizeNote(); toast("Sent. The answer comes here."); await refresh(); }
  catch (e) { toast(e.message); }
};
$("show-diff").onclick = () => toggle("diff");
$("show-report").onclick = () => toggle("report");
$("toast").lastElementChild.onclick = async () => {
  const id = undoable;
  try { await post("/api/undo", { id }); $("toast").hidden = true; await refresh(); select(id); } catch (e) { toast(e.message); }
};
addEventListener("keydown", e => {
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  if (e.target.id === "note") { if (e.key === "Escape") e.target.blur(); return; }
  const a = asks.find(x => x.id === current), w = open(), at = w.findIndex(x => x.id === current);
  if (/^[1-9]$/.test(e.key) && a && a.options[e.key - 1]) answer(a.options[e.key - 1][0]);
  else if (e.key === "t" && a) discussInTerminal();
  else if (e.key === "d") toggle("diff");
  else if (e.key === "r") toggle("report");
  else if (e.key === "n") { $("note").focus(); e.preventDefault(); }
  else if (e.key === "j" && w[at + 1]) select(w[at + 1].id);
  else if (e.key === "k" && w[at - 1]) select(w[at - 1].id);
});
refresh();
setInterval(refresh, 4000);
