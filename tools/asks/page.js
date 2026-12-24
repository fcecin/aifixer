"use strict";
const $ = id => document.getElementById(id);
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
let asks = [], current = null, shown = "", drawn = "", undoable = null, busy = false, down = false, agentName = "Agent", pageTitle = "", repoPath = "";
let lastState = "";   // the state of the ask on the sheet when the page drew it
let marked = null;    // the ask that the list shows as current
let calmUntil = 0;    // no ruling before this time
let left = null;      // the ask that the agent closed while it was on the sheet

const open = () => asks.filter(a => a.state === "open");
// The open ask to show after `id`: the next one in the list, or else the first one.
const openAfter = id => (asks.slice(asks.findIndex(a => a.id === id) + 1).find(a => a.state === "open") || open()[0] || {}).id || null;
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

// With no ask on the sheet, the text in its place says this.
function drawDown(a) {
  $("down").hidden = !down || !a;
  $("down").textContent = `The asks server stopped, so ${agentName} gets no ruling and no note now. Tell ${agentName} in the terminal to start it again.`;
}

function drawLeft() {
  $("left").hidden = !left;
  if (!left) return;
  const { id, title, outcome } = left, b = el("button", "", "Show it");
  b.onclick = () => select(id);
  $("left").replaceChildren(el("span", "", `${agentName} closed "${title}". ${outcome || ""}`), b);
}

// An ask that is done takes only notes.
function drawOutcome(a) {
  const box = el("div", "outcome"), next = openAfter(a.id);
  box.append(el("strong", "", a.choice ? `Closed: ${labelOf(a)}` : "Closed"), el("p", "", a.outcome || ""));
  if (next) {
    const b = el("button", "", "Next ask");
    b.append(el("kbd", "", "j"));
    b.onclick = () => select(next);
    box.append(b);
  }
  $("tray-row").replaceChildren(box);
}

function drawTrays(a) {
  $("trays").hidden = !a;
  if (!a) return;
  sizeNote();   // a hidden box has no height, so this comes after the trays are on the page
  const done = a.state === "done";
  $("note").placeholder = done ? `This ask is closed. ${agentName} still gets a note.` : "Optional. It goes with your ruling.";
  if (done) { drawOutcome(a); return; }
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
  current = id; lastState = ""; left = null;
  $("note").value = "";
  $("bench").scrollTop = 0;
  $("sheet").classList.remove("filed");
}

function select(id) {
  if (id !== current) show(id);
  draw(true);
}

// The agent closed the ask on the sheet. The page goes on, as it does after a ruling here. A note that is not sent yet
// keeps the ask on the sheet.
function leaveClosed(a) {
  if (!a || a.state !== "done" || lastState !== "open" || $("note").value.trim()) return;
  show(openAfter(a.id));
  left = a;
  calmUntil = Date.now() + 1000;   // a key that was meant for the closed ask does not rule on the next one
}

let status = "";
function draw(force) {
  const next = openAfter(current);
  if (next !== current && !asks.some(a => a.id === current)) show(next);
  leaveClosed(asks.find(x => x.id === current));
  const a = asks.find(x => x.id === current);
  lastState = a ? a.state : "";
  // The drawers show one version of one ask. `add --again` makes a new version, with a new `asked` time.
  const version = a ? `${a.id} ${a.asked}` : "";
  if (version !== shown) {
    shown = version;
    for (const kind of ["diff", "report"]) { $(kind).hidden = true; $(`show-${kind}`).setAttribute("aria-expanded", "false"); }
  }
  const key = JSON.stringify([asks, current, status, down, agentName, pageTitle, repoPath]);
  if (!force && key === drawn) return;
  drawn = key;
  drawRail(status); drawDown(a); drawLeft(); drawSheet(a); drawTrays(a);
  const item = document.querySelector("#queue [aria-current]");
  if (item && current !== marked) item.scrollIntoView({ block: "nearest" });
  marked = current;
}

async function refresh() {
  try {
    const v = await get("/api/asks");
    down = false; asks = v.asks; status = v.status; agentName = v.agent_name || "Agent";
    pageTitle = v.title || ""; repoPath = v.repo || "";
  } catch (e) { down = true; if (!asks.length) current = null; }
  if (!busy) draw();
}

const canRule = a => a && a.state !== "done" && !busy && Date.now() >= calmUntil;

async function answer(choice) {
  const a = asks.find(x => x.id === current);
  if (!canRule(a)) return;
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
    show(openAfter(a.id));
    draw(true);
  } catch (e) { toast(e.message); }
  busy = false;
}

async function discussInTerminal() {
  const a = asks.find(x => x.id === current);
  if (!canRule(a)) return;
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
    show(openAfter(a.id));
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
async function sendNote() {
  if (!$("note").value.trim() || !current) return;
  try { await post("/api/note", { id: current, note: $("note").value }); $("note").value = ""; sizeNote(); toast("Sent. The answer comes here."); await refresh(); }
  catch (e) { toast(e.message); }
}
$("send-note").onclick = sendNote;
$("show-diff").onclick = () => toggle("diff");
$("show-report").onclick = () => toggle("report");
$("toast").lastElementChild.onclick = async () => {
  const id = undoable;
  try { await post("/api/undo", { id }); $("toast").hidden = true; await refresh(); select(id); } catch (e) { toast(e.message); }
};
addEventListener("keydown", e => {
  if (e.target.id === "note") {
    if (e.key === "Escape" && !e.ctrlKey && !e.metaKey && !e.altKey) e.target.blur();
    else if (e.key === "Enter" && (e.ctrlKey || e.metaKey) && !e.altKey) { e.preventDefault(); sendNote(); }
    return;
  }
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  const a = asks.find(x => x.id === current), w = open(), at = w.findIndex(x => x.id === current);
  const next = at < 0 ? openAfter(current) : (w[at + 1] || {}).id;
  if (/^[1-9]$/.test(e.key) && a && a.options[e.key - 1]) answer(a.options[e.key - 1][0]);
  else if (e.key === "t" && a) discussInTerminal();
  else if (e.key === "d") toggle("diff");
  else if (e.key === "r") toggle("report");
  else if (e.key === "n") { $("note").focus(); e.preventDefault(); }
  else if (e.key === "j" && next) select(next);
  else if (e.key === "k" && w[at - 1]) select(w[at - 1].id);
});
refresh();
setInterval(refresh, 4000);
