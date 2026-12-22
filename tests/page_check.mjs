// Runs `tools/asks/page.js` against a live server, with a small substitute for the DOM.
// Usage: node page_check.mjs URL PAGE_JS ASKS_DIR
// `tests/test_asks.py` starts it with one open ask, A1, that has a commit and a reply of the agent "Robo".
import assert from "node:assert/strict";
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import vm from "node:vm";

if (!globalThis.fetch) process.exit(77); // node is older than 18
const [url, script, dir] = process.argv.slice(2);

class El {
  children = []; hidden = false; value = ""; attributes = {}; dataset = {}; classes = new Set(); scrollHeight = 0;
  style = { setProperty() {} };
  classList = { add: c => this.classes.add(c), remove: c => this.classes.delete(c) };
  append(...nodes) { this.children.push(...nodes); }
  replaceChildren(...nodes) { this.children = nodes; }
  setAttribute(name, value) { this.attributes[name] = value; }
  getBoundingClientRect() { return { left: 0, top: 0, bottom: 0, width: 0, height: 0 }; }
  get firstElementChild() { return this.children[0]; }
  get lastElementChild() { return this.children.at(-1); }
  get textContent() { return this.children.map(c => typeof c === "string" ? c : c.textContent).join(""); }
  set textContent(text) { this.children = [String(text)]; }
}

const elements = {}, $ = id => elements[id] ??= new El();
for (const id of ["toast", "past"]) $(id).append(new El(), new El());
let keydown, poll;
const page = vm.createContext({
  document: { getElementById: $, createElement: () => new El(), querySelector: () => new El() },
  fetch: (path, options) => fetch(new URL(path, url), options),
  addEventListener: (_, handler) => { keydown = handler; },
  setInterval: handler => { poll = handler; },
  setTimeout() {}, clearTimeout() {}, matchMedia: () => ({ matches: true }), CSS: { escape: x => x },
});
vm.runInContext(readFileSync(script, "utf8"), page);

const press = key => keydown({ key, target: {}, preventDefault() {} });
const load = id => JSON.parse(readFileSync(join(dir, `${id}.json`), "utf8"));
const save = ask => writeFileSync(join(dir, `${ask.id}.json`), JSON.stringify(ask));
async function until(what, condition) {
  for (let i = 0; i < 500; i++) {
    if (condition()) return;
    await new Promise(resolve => setTimeout(resolve, 10));
  }
  assert.fail(`this did not happen: ${what}`);
}

async function answerWithTheChangeOpen(id) {
  assert.equal($("title").textContent, `Ask ${id}`);
  press("d");
  await until(`the change of ${id} is open`, () => !$("diff").hidden);
  $("note").value = `for ${id}`;
  press("1");
  await until(`the ruling on ${id} is on disk`, () => load(id).state === "answered");
  assert.deepEqual([load(id).choice, load(id).note], ["fixed", `for ${id}`]);
}
function checkThatTheSheetIsClean(id) {
  assert.equal($("title").textContent, `Ask ${id}`);
  assert.ok($("diff").hidden, `${id} does not show the change of the ask before it`);
  assert.equal($("note").value, "", `${id} does not have the note for the ask before it`);
  assert.ok(!$("sheet").classes.has("filed"), `the sheet of ${id} is not folded away`);
}

await until("the page shows A1", () => $("title").textContent === "Ask A1");
assert.equal($("thread").children[0].firstElementChild.textContent, "Robo", "the reply has the name of the agent");
assert.ok($("project").textContent.length > 0, "the rail shows the project title");
assert.ok($("repo").textContent.length > 0, "the rail shows the repo path");
assert.equal(page.document.title, `(1) ${$("project").textContent} · Asks`, "the browser tab shows the count and project title");

// The next ask waits already.
save({ ...load("A1"), id: "B1", title: "Ask B1", order: load("A1").order + 1 });
await poll();
await answerWithTheChangeOpen("A1");
await until("the page shows B1", () => $("title").textContent === "Ask B1");
checkThatTheSheetIsClean("B1");

// No other ask waits. The next one comes later.
await answerWithTheChangeOpen("B1");
await until("no ask waits", () => !$("empty").hidden);
save({ ...load("B1"), id: "A2", title: "Ask A2", state: "open", choice: null, note: "" });
await poll();
checkThatTheSheetIsClean("A2");

// The agent asks A2 again, with a new change.
press("d");
await until("the change of A2 is open", () => !$("diff").hidden);
save({ ...load("A2"), title: "New facts", asked: "later" });
await poll();
assert.equal($("title").textContent, "New facts");
assert.ok($("diff").hidden, "the old change of A2 is closed");

// A2 disappears while the user writes a note for it.
$("note").value = "for A2";
save({ ...load("A2"), id: "C1", title: "Ask C1" });
save({ id: "A2" }); // not an ask now
await poll();
checkThatTheSheetIsClean("C1");

// The user sends C1 to the terminal with hotkey `t`.
$("note").value = "let us talk about C1";
press("t");
await until("C1 is marked discuss on disk", () => load("C1").state === "discuss");
assert.deepEqual([load("C1").choice, load("C1").note], ["discuss", "let us talk about C1"]);
await until("no ask waits", () => !$("empty").hidden);
page.fetch = () => Promise.reject(new Error("the server stopped"));
await poll();
assert.match($("empty").textContent, /Tell Robo in the terminal to start it again/);
