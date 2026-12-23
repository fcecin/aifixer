(() => {
  const $ = id => document.getElementById(id);
  const HDR = { "Content-Type": "application/json", "X-Prosebench": "1" };

  let state = { proposals: [], inbox: [], taste: "", voice: { available: false, state: "idle" } };
  let activeId = null;
  let splitMode = false;
  let voiceLive = false;
  let browserRec = null;
  let es = null;
  let toastTimer = null;

  function toast(msg) {
    const el = $("toast");
    el.textContent = msg;
    el.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { el.hidden = true; }, 2600);
  }

  async function api(path, body) {
    const opts = body === undefined
      ? { cache: "no-store" }
      : { method: "POST", headers: HDR, body: JSON.stringify(body) };
    const r = await fetch(path, opts);
    const data = await r.json();
    if (!r.ok) throw new Error(data.error || `HTTP ${r.status}`);
    return data;
  }

  function appendTranscript(chunkText) {
    const t = $("transcript");
    const cur = t.value.trim();
    t.value = cur ? `${cur} ${chunkText}` : chunkText;
    t.scrollTop = t.scrollHeight;
  }

  function currentProposal() {
    if (!activeId) return null;
    return state.proposals.find(p => p.id === activeId) || null;
  }

  function selectDefault() {
    const open = state.proposals.find(p => p.state === "open");
    if (activeId && state.proposals.some(p => p.id === activeId)) {
      const cur = currentProposal();
      if (cur && cur.state === "done" && open && !$("transcript").value.trim()) {
        activeId = open.id;
      }
      return;
    }
    activeId = open ? open.id : (state.proposals[0] ? state.proposals[0].id : null);
  }

  function renderDiff(ops) {
    const box = $("diff-inline");
    box.replaceChildren();
    for (const op of ops) {
      if (op.op === "eq") {
        box.append(document.createTextNode(op.text));
      } else {
        const el = document.createElement(op.op === "del" ? "del" : "ins");
        el.textContent = op.text;
        box.append(el);
      }
    }
  }

  function renderThread(container, items) {
    container.replaceChildren();
    if (!items || !items.length) {
      container.hidden = true;
      return;
    }
    container.hidden = false;
    for (const m of items) {
      const div = document.createElement("div");
      div.className = `msg ${m.by === "agent" ? "agent" : "human"}`;
      const meta = document.createElement("div");
      meta.className = "msg-by";
      meta.textContent = `${m.by || "human"}${m.choice ? " · " + m.choice : ""}${m.at ? " · " + m.at : ""}`;
      const body = document.createElement("div");
      body.textContent = m.text || "";
      div.append(meta, body);
      container.append(div);
    }
  }

  function render() {
    $("project").textContent = state.title || "prosebench";
    $("repo").textContent = state.repo || "";
    const openItems = state.proposals.filter(p => p.state === "open");
    const closedItems = state.proposals.filter(p => p.state !== "open");
    const openCount = openItems.length;
    document.title = openCount ? `(${openCount}) ${state.title} · Prosebench` : `${state.title} · Prosebench`;
    $("counts").textContent = String(openCount);
    $("closed-counts").textContent = String(closedItems.length);
    $("closed-wrap").hidden = closedItems.length === 0;

    $("taste-list").textContent = state.taste.trim() || "No rules logged yet.";
    if (state.status) {
      $("status-box").hidden = false;
      $("status-box").textContent = state.status;
    } else {
      $("status-box").hidden = true;
    }

    function fillQueue(container, items, emptyText) {
      container.replaceChildren();
      if (!items.length && emptyText) {
        const div = document.createElement("div");
        div.className = "hint";
        div.textContent = emptyText;
        container.append(div);
        return;
      }
      for (const p of items) {
        const btn = document.createElement("button");
        btn.type = "button";
        const rejCls = p.choice === "reject" ? "rejected" : "";
        btn.className = `q-item ${p.id === activeId ? "active" : ""} ${p.state} ${rejCls}`;
        const meta = document.createElement("div");
        meta.className = "q-meta";
        const icon = p.state === "open" ? "○" : (p.choice === "reject" ? "✕" : (p.choice === "skip" ? "–" : "✓"));
        meta.textContent = `${icon} ${p.scale} · ${p.state}${p.choice ? " (" + p.choice + ")" : ""}`;
        const label = document.createElement("div");
        label.textContent = p.title;
        btn.append(meta, label);
        btn.addEventListener("click", () => { activeId = p.id; render(); });
        container.append(btn);
      }
    }
    fillQueue($("queue"), openItems, "All open items handled.");
    fillQueue($("closed-queue"), closedItems, "");

    const p = currentProposal();
    if (!p) {
      $("sheet").hidden = true;
      $("empty").hidden = false;
      $("proposal-actions").hidden = true;
      renderThread($("global-thread"), state.inbox);
      return;
    }

    $("sheet").hidden = false;
    $("empty").hidden = true;
    $("proposal-actions").hidden = false;

    const sb = $("scale-badge");
    sb.textContent = p.scale.toUpperCase();
    sb.className = `badge ${p.scale}`;
    $("location").textContent = [p.file, p.location].filter(Boolean).join(" · ");
    $("state-badge").textContent = p.state + (p.choice ? ` (${p.choice})` : "");
    $("title").textContent = p.title;

    const vb = $("verdict-banner");
    vb.replaceChildren();
    if (p.state === "decided" || p.state === "done") {
      const labelMap = { accept: "Keep After", reject: "Keep Before", skip: "Skipped" };
      const chosenLabel = labelMap[p.choice] || `Variant: ${p.choice || p.state}`;
      const cls = p.choice === "reject" ? "rej" : (p.choice === "skip" ? "skip" : "ok");
      const verb = p.state === "done" ? "APPLIED" : "DECIDED";
      vb.className = `verdict-banner ${cls}`;
      const txt = document.createElement("span");
      txt.textContent = `${p.choice === "reject" ? "✕" : (p.choice === "skip" ? "–" : "✓")} ${verb}: ${chosenLabel}`
        + (p.outcome ? ` · ${p.outcome}` : "");
      const reopenBtn = document.createElement("button");
      reopenBtn.type = "button";
      reopenBtn.className = "reopen-btn";
      reopenBtn.textContent = "Reopen";
      reopenBtn.addEventListener("click", () => reopen(p.id).catch(e => toast(e.message)));
      vb.append(txt, reopenBtn);
      vb.hidden = false;
    } else {
      vb.hidden = true;
    }

    $("btn-accept").classList.toggle("chosen", p.choice === "accept");
    $("btn-reject").classList.toggle("chosen", p.choice === "reject");
    $("btn-skip").classList.toggle("chosen", p.choice === "skip");

    if (p.rationale) {
      $("rationale").hidden = false;
      $("rationale").textContent = p.rationale;
    } else {
      $("rationale").hidden = true;
    }

    $("ctx-before").hidden = !p.context_before;
    $("ctx-before").textContent = p.context_before || "";
    $("ctx-after").hidden = !p.context_after;
    $("ctx-after").textContent = p.context_after || "";

    renderDiff(p.diff || []);
    $("before-text").textContent = p.before || "";
    $("after-text").textContent = p.after || "";
    $("diff-inline").hidden = splitMode;
    $("diff-split").hidden = !splitMode;
    $("tab-inline").classList.toggle("active", !splitMode);
    $("tab-split").classList.toggle("active", splitMode);

    const vBox = $("variants");
    vBox.replaceChildren();
    if (p.variants && p.variants.length) {
      vBox.hidden = false;
      p.variants.forEach((v, idx) => {
        const card = document.createElement("button");
        card.type = "button";
        card.className = `variant-card ${p.choice === v.key ? "chosen" : ""}`;
        const head = document.createElement("div");
        head.className = "variant-head";
        const kbd = document.createElement("kbd");
        kbd.textContent = String(idx + 3);
        const span = document.createElement("span");
        span.textContent = `${v.label} (${v.key})`;
        head.append(kbd, span);
        const body = document.createElement("div");
        body.className = "variant-body";
        body.textContent = v.text;
        card.append(head, body);
        card.addEventListener("click", () => decide(v.key));
        vBox.append(card);
      });
    } else {
      vBox.hidden = true;
    }

    renderThread($("thread"), p.thread);
  }

  async function refresh() {
    try {
      state = await api("/api/state");
      selectDefault();
      updateVoiceUi(state.voice);
      render();
    } catch (_e) {
      /* transient poll hiccup */
    }
  }

  function updateVoiceUi(v) {
    if (!v) return;
    const running = v.state === "ready" || v.state === "loading" || v.state === "starting";
    if (!browserRec) voiceLive = running;
    $("mic-btn").classList.toggle("live", voiceLive);
    $("mic-label").textContent = voiceLive ? "Stop Voice (F2)" : "Start Voice (F2)";
    if (browserRec) {
      $("voice-stat").textContent = "Browser Speech live (no local whisper)";
    } else if (v.state === "loading" || v.state === "starting") {
      $("voice-stat").textContent = `Loading ${v.model} (O(1) stateless)...`;
    } else if (v.state === "ready") {
      const ms = v.chunk_count ? ` · chunk #${v.chunk_count} (${v.last_chunk_ms} ms)` : "";
      $("voice-stat").textContent = `O(1) ${v.engine || "whisper"} (${v.model})${ms}`;
    } else if (v.state === "error") {
      $("voice-stat").textContent = `Voice error: ${v.error}`;
    } else if (!v.available) {
      const hasWeb = !!(window.SpeechRecognition || window.webkitSpeechRecognition);
      $("voice-stat").textContent = hasWeb ? "Browser Speech ready (click Start Voice)" : "Text mode (install faster-whisper for local mic)";
    } else {
      $("voice-stat").textContent = `O(1) ${v.model} ready (max ${v.max_chunk_sec}s chunks)`;
    }
  }

  function connectSse() {
    if (typeof EventSource === "undefined") return;
    es = new EventSource("/api/voice/stream");
    es.onmessage = ev => {
      try {
        const msg = JSON.parse(ev.data);
        if (msg.type === "hello") {
          updateVoiceUi(msg.voice);
        } else if (msg.type === "status") {
          state.voice = Object.assign({}, state.voice, msg);
          updateVoiceUi(state.voice);
        } else if (msg.type === "level") {
          const pct = Math.min(100, Math.round((msg.rms / 2400) * 100));
          $("meter-fill").style.width = `${pct}%`;
        } else if (msg.type === "chunk") {
          appendTranscript(msg.text);
          state.voice.chunk_count = msg.seq;
          state.voice.last_chunk_ms = msg.decode_ms;
          updateVoiceUi(state.voice);
        } else if (msg.type === "error") {
          state.voice.state = "error";
          state.voice.error = msg.message;
          updateVoiceUi(state.voice);
          toast(msg.message);
        }
      } catch (_e) {}
    };
  }

  async function toggleVoice() {
    if (voiceLive) {
      if (browserRec) {
        browserRec.stop();
        browserRec = null;
        voiceLive = false;
        $("meter-fill").style.width = "0%";
        updateVoiceUi(state.voice);
        return;
      }
      const res = await api("/api/voice/stop", {});
      state.voice = res.voice;
      voiceLive = false;
      $("meter-fill").style.width = "0%";
      updateVoiceUi(state.voice);
      return;
    }
    if (state.voice && state.voice.available) {
      const res = await api("/api/voice/start", {});
      state.voice = res.voice;
      voiceLive = true;
      updateVoiceUi(state.voice);
      return;
    }
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (SR) {
      browserRec = new SR();
      browserRec.continuous = true;
      browserRec.interimResults = false;
      browserRec.onresult = ev => {
        for (let i = ev.resultIndex; i < ev.results.length; i++) {
          if (ev.results[i].isFinal) appendTranscript(ev.results[i][0].transcript.trim());
        }
      };
      browserRec.onend = () => { if (browserRec) try { browserRec.start(); } catch (_e) {} };
      browserRec.start();
      voiceLive = true;
      updateVoiceUi(state.voice);
      return;
    }
    toast("No local faster-whisper or browser SpeechRecognition available; type directly.");
  }

  async function reopen(id) {
    await api("/api/reopen", { id });
    toast(`Reopened ${id}`);
    activeId = id;
    await refresh();
  }

  async function decide(choice) {
    const p = currentProposal();
    if (!p) return;
    const prevIdx = state.proposals.findIndex(x => x.id === p.id);
    const note = $("transcript").value.trim();
    await api("/api/decide", { id: p.id, choice, note });
    $("transcript").value = "";
    toast(`Recorded: ${choice} (${p.id})`);
    await refresh();
    // Advance forward to the next open item after the current one; only wrap if none follow.
    const after = state.proposals.slice(prevIdx + 1).find(x => x.state === "open");
    const wrap = state.proposals.slice(0, Math.max(0, prevIdx)).find(x => x.state === "open");
    const nextOpen = after || wrap;
    if (nextOpen) { activeId = nextOpen.id; render(); }
  }

  async function sendInstruction() {
    const text = $("transcript").value.trim();
    if (!text) return toast("Speak or type a note first.");
    const p = currentProposal();
    const id = p ? p.id : "global";
    await api("/api/instruct", { id, text });
    $("transcript").value = "";
    toast(`Sent note (${id})`);
    await refresh();
  }

  $("tab-inline").addEventListener("click", () => { splitMode = false; render(); });
  $("tab-split").addEventListener("click", () => { splitMode = true; render(); });
  $("mic-btn").addEventListener("click", () => toggleVoice().catch(e => toast(e.message)));
  $("clear-btn").addEventListener("click", () => { $("transcript").value = ""; });
  $("btn-accept").addEventListener("click", () => decide("accept").catch(e => toast(e.message)));
  $("btn-reject").addEventListener("click", () => decide("reject").catch(e => toast(e.message)));
  $("btn-skip").addEventListener("click", () => decide("skip").catch(e => toast(e.message)));
  $("btn-instruct").addEventListener("click", () => sendInstruction().catch(e => toast(e.message)));
  $("taste-form").addEventListener("submit", async ev => {
    ev.preventDefault();
    const rule = $("taste-input").value.trim();
    if (!rule) return;
    await api("/api/taste", { rule });
    $("taste-input").value = "";
    await refresh();
  });

  window.addEventListener("keydown", ev => {
    const inInput = ev.target && (ev.target.tagName === "TEXTAREA" || ev.target.tagName === "INPUT");
    if (ev.key === "F2") {
      ev.preventDefault();
      toggleVoice().catch(e => toast(e.message));
      return;
    }
    if (ev.key === "Enter" && (ev.ctrlKey || ev.metaKey)) {
      ev.preventDefault();
      sendInstruction().catch(e => toast(e.message));
      return;
    }
    if (ev.key === "Escape") {
      $("transcript").value = "";
      return;
    }
    if (inInput) return;
    if (ev.key === " ") { ev.preventDefault(); toggleVoice().catch(e => toast(e.message)); }
    else if (ev.key === "1") decide("accept").catch(e => toast(e.message));
    else if (ev.key === "2") decide("reject").catch(e => toast(e.message));
    else if (ev.key === "s") decide("skip").catch(e => toast(e.message));
    else if (ev.key >= "3" && ev.key <= "9") {
      const p = currentProposal();
      const idx = Number(ev.key) - 3;
      if (p && p.variants && p.variants[idx]) decide(p.variants[idx].key).catch(e => toast(e.message));
    }
  });

  connectSse();
  refresh();
  setInterval(refresh, 2500);
})();
