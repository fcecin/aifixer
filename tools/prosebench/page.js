(() => {
  const $ = id => document.getElementById(id);
  const HDR = { "Content-Type": "application/json", "X-Prosebench": "1" };

  let state = {
    proposals: [],
    inbox: [],
    taste: "",
    voice: { available: false, state: "idle" },
    preview: { enabled: false },
  };
  // viewMode: "read" | "talk" | "proposal"
  let viewMode = null;
  let activeId = null;
  let splitMode = false;
  let voiceLive = false;
  let voiceBusy = false;
  let browserRec = null;
  let es = null;
  let toastTimer = null;
  let quotedText = "";
  let livePartial = "";
  let loadedPreviewMtime = null;
  let pendingScrollY = null;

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

  function setLivePartial(text) {
    livePartial = (text || "").trim();
    const el = $("live-partial");
    if (livePartial) {
      el.hidden = false;
      el.textContent = `● ${livePartial}`;
    } else {
      el.hidden = true;
      el.textContent = "";
    }
  }

  function consumeTranscript() {
    const base = $("transcript").value.trim();
    const full = base && livePartial ? `${base} ${livePartial}` : (base || livePartial);
    $("transcript").value = "";
    setLivePartial("");
    return full.trim();
  }

  function appendTranscript(chunkText) {
    setLivePartial("");
    const t = $("transcript");
    const cur = t.value.trim();
    t.value = cur ? `${cur} ${chunkText}` : chunkText;
    t.scrollTop = t.scrollHeight;
  }

  function currentProposal() {
    if (viewMode !== "proposal" || !activeId) return null;
    return state.proposals.find(p => p.id === activeId) || null;
  }

  function selectDefault() {
    if (viewMode === "read" && state.preview && state.preview.enabled) return;
    if (viewMode === "talk") return;
    if (viewMode === "proposal" && activeId && state.proposals.some(p => p.id === activeId)) {
      return;
    }
    const open = state.proposals.find(p => p.state === "open");
    if (open) {
      viewMode = "proposal";
      activeId = open.id;
    } else if (state.preview && state.preview.enabled) {
      viewMode = "read";
      activeId = null;
    } else {
      viewMode = "talk";
      activeId = null;
    }
  }

  function setQuote(text) {
    quotedText = (text || "").replace(/\s+/g, " ").trim();
    if (quotedText.length > 600) quotedText = quotedText.slice(0, 597).trim() + "...";
    renderQuoteBar();
  }

  function renderQuoteBar() {
    if (quotedText) {
      $("quote-bar").hidden = false;
      $("quote-text").textContent = `"${quotedText}"`;
    } else {
      $("quote-bar").hidden = true;
      $("quote-text").textContent = "";
    }
  }

  function bindPreviewSelection() {
    const frame = $("preview-frame");
    try {
      const win = frame.contentWindow;
      const doc = frame.contentDocument;
      if (!win || !doc) return;
      if (pendingScrollY !== null) {
        win.scrollTo(0, pendingScrollY);
        pendingScrollY = null;
      }
      const capture = () => {
        try {
          const sel = (win.getSelection() || "").toString().trim();
          if (sel && sel.length >= 2) {
            setQuote(sel);
          }
        } catch (_) {}
      };
      doc.addEventListener("mouseup", capture);
      doc.addEventListener("keyup", capture);
      doc.addEventListener("keydown", ev => {
        if (ev.repeat) return;
        if (ev.key === "F2") {
          ev.preventDefault();
          toggleVoice().catch(e => toast(e.message));
        } else if (ev.key === "Enter" && (ev.ctrlKey || ev.metaKey)) {
          ev.preventDefault();
          sendInstruction().catch(e => toast(e.message));
        }
      });
    } catch (_) {}
  }

  function syncPreview(forceReload = false) {
    const pv = state.preview || {};
    if (!pv.enabled) return;
    const frame = $("preview-frame");
    $("preview-name").textContent = pv.name || "HTML";
    $("preview-popout").href = pv.url;
    const mtime = pv.mtime || 0;
    if (loadedPreviewMtime === null || forceReload || loadedPreviewMtime !== mtime) {
      const wasLoaded = loadedPreviewMtime !== null;
      if (wasLoaded) {
        try {
          pendingScrollY = frame.contentWindow ? frame.contentWindow.scrollY : 0;
        } catch (_) {
          pendingScrollY = null;
        }
      }
      loadedPreviewMtime = mtime;
      frame.src = `${pv.url}?t=${mtime || Date.now()}`;
      if (wasLoaded && !forceReload) {
        toast("Document reloaded");
      }
    }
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
    $("inbox-counts").textContent = String((state.inbox || []).length);

    const pvEnabled = Boolean(state.preview && state.preview.enabled);
    $("nav-read").hidden = !pvEnabled;
    $("nav-read").classList.toggle("active", viewMode === "read");
    $("nav-talk").classList.toggle("active", viewMode === "talk");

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
        const isActive = viewMode === "proposal" && p.id === activeId;
        btn.className = `q-item ${isActive ? "active" : ""} ${p.state} ${rejCls}`;
        const meta = document.createElement("div");
        meta.className = "q-meta";
        const icon = p.state === "open" ? "○" : (p.choice === "reject" ? "✕" : (p.choice === "skip" ? "–" : "✓"));
        const tag = p.origin === "human" ? "YOU · " : "";
        meta.textContent = `${icon} ${tag}${p.scale} · ${p.state}${p.choice ? " (" + p.choice + ")" : ""}`;
        const label = document.createElement("div");
        label.textContent = p.title;
        btn.append(meta, label);
        btn.addEventListener("click", () => {
          viewMode = "proposal";
          activeId = p.id;
          render();
        });
        container.append(btn);
      }
    }
    fillQueue($("queue"), openItems, "All open items handled.");
    fillQueue($("closed-queue"), closedItems, "");

    renderQuoteBar();

    $("desk").classList.toggle("reading", viewMode === "read");
    $("reader-pane").hidden = viewMode !== "read";
    $("talk-pane").hidden = viewMode !== "talk";

    if (viewMode === "read") {
      $("sheet").hidden = true;
      $("proposal-actions").hidden = true;
      $("target-pill").textContent = "Reader -> General / New Item";
      $("send-label").textContent = "Send to General";
      syncPreview(false);
      return;
    }

    if (viewMode === "talk") {
      $("sheet").hidden = true;
      $("proposal-actions").hidden = true;
      $("target-pill").textContent = "General Talk";
      $("send-label").textContent = "Send to General";
      renderThread($("global-thread"), state.inbox);
      return;
    }

    const p = currentProposal();
    if (!p) {
      $("sheet").hidden = true;
      $("talk-pane").hidden = false;
      $("proposal-actions").hidden = true;
      $("target-pill").textContent = "General Talk";
      $("send-label").textContent = "Send to General";
      renderThread($("global-thread"), state.inbox);
      return;
    }

    $("sheet").hidden = false;
    const hasChoices = Boolean(p.after || (p.variants && p.variants.length));
    $("proposal-actions").hidden = !hasChoices;
    $("target-pill").textContent = `Item: ${p.id}`;
    $("send-label").textContent = "Send Note";

    const sb = $("scale-badge");
    sb.textContent = (p.scale || "meso").toUpperCase();
    sb.className = `badge ${p.scale || "meso"}`;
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

    const hasProseCard = Boolean(p.before || p.after || p.context_before || p.context_after);
    $("prose-card").hidden = !hasProseCard;
    $("view-tabs").hidden = !hasChoices;

    $("ctx-before").hidden = !p.context_before;
    $("ctx-before").textContent = p.context_before || "";
    $("ctx-after").hidden = !p.context_after;
    $("ctx-after").textContent = p.context_after || "";

    if (p.before && !p.after && p.origin === "human") {
      $("diff-inline").textContent = p.before;
      $("diff-inline").hidden = false;
      $("diff-split").hidden = true;
    } else {
      renderDiff(p.diff || []);
      $("before-text").textContent = p.before || "";
      $("after-text").textContent = p.after || "";
      $("diff-inline").hidden = splitMode;
      $("diff-split").hidden = !splitMode;
      $("tab-inline").classList.toggle("active", !splitMode);
      $("tab-split").classList.toggle("active", splitMode);
    }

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

  function updateVoiceUI(v) {
    if (!v) return;
    const live = v.state === "listening" || v.state === "ready" || v.state === "starting" || v.state === "loading";
    voiceLive = live;
    $("mic-btn").classList.toggle("live", live);
    $("mic-label").textContent = live ? "Stop Voice (F2)" : "Start Voice (F2)";
    if (v.state === "listening" || v.state === "ready") {
      const ms = v.last_chunk_ms ? ` · ${v.last_chunk_ms} ms` : "";
      const eng = v.engine === "sherpa-onnx" ? "live streaming" : (v.model || "whisper");
      $("voice-stat").textContent = `Listening (${eng})${ms}`;
    } else if (v.state === "starting" || v.state === "loading") {
      $("voice-stat").textContent = "Starting local voice engine...";
    } else if (v.error) {
      $("voice-stat").textContent = v.error;
    } else if (v.available) {
      const eng = v.note === "sherpa-onnx" ? "live streaming ready" : `${v.model || "whisper"} ready`;
      $("voice-stat").textContent = `O(1) local STT (${eng})`;
    } else {
      $("voice-stat").textContent = "Type or use browser mic fallback";
    }
  }

  function connectSSE() {
    if (es) es.close();
    es = new EventSource("/api/voice/stream");
    es.onmessage = ev => {
      try {
        const msg = JSON.parse(ev.data);
        if (msg.type === "hello" && msg.voice) {
          updateVoiceUI(msg.voice);
        } else if (msg.type === "status") {
          state.voice = Object.assign({}, state.voice, msg);
          updateVoiceUI(state.voice);
        } else if (msg.type === "level") {
          const pct = Math.min(100, Math.round((msg.rms || 0) / 28));
          $("meter-fill").style.width = `${pct}%`;
        } else if (msg.type === "partial") {
          setLivePartial(msg.text || "");
          if (msg.decode_ms) {
            state.voice.last_chunk_ms = msg.decode_ms;
            updateVoiceUI(state.voice);
          }
        } else if (msg.type === "chunk" && msg.text) {
          appendTranscript(msg.text);
          state.voice.last_chunk_ms = msg.decode_ms || 0;
          updateVoiceUI(state.voice);
        } else if (msg.type === "error") {
          toast(`Voice: ${msg.message}`);
          updateVoiceUI({ state: "error", error: msg.message });
        }
      } catch (_) {}
    };
  }

  function toggleBrowserFallback() {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) return false;
    if (browserRec) {
      browserRec.stop();
      browserRec = null;
      updateVoiceUI({ state: "idle", available: false });
      return true;
    }
    browserRec = new SR();
    browserRec.continuous = true;
    browserRec.interimResults = false;
    browserRec.onresult = ev => {
      for (let i = ev.resultIndex; i < ev.results.length; i++) {
        if (ev.results[i].isFinal) {
          appendTranscript(ev.results[i][0].transcript.trim());
        }
      }
    };
    browserRec.onerror = () => { browserRec = null; updateVoiceUI({ state: "idle" }); };
    browserRec.onend = () => { browserRec = null; updateVoiceUI({ state: "idle" }); };
    browserRec.start();
    updateVoiceUI({ state: "listening", model: "browser" });
    return true;
  }

  async function toggleVoice() {
    if (voiceBusy) return;
    if (browserRec) {
      toggleBrowserFallback();
      return;
    }
    if (state.voice && state.voice.available) {
      voiceBusy = true;
      try {
        const res = await api(voiceLive ? "/api/voice/stop" : "/api/voice/start", {});
        state.voice = res.voice;
        updateVoiceUI(state.voice);
      } finally {
        voiceBusy = false;
      }
      return;
    }
    if (toggleBrowserFallback()) return;
    toast("No local faster-whisper or browser SpeechRecognition available; type directly.");
  }

  async function reopen(id) {
    await api("/api/reopen", { id });
    toast(`Reopened ${id}`);
    viewMode = "proposal";
    activeId = id;
    await refresh();
  }

  async function decide(choice) {
    const p = currentProposal();
    if (!p) return;
    const prevIdx = state.proposals.findIndex(x => x.id === p.id);
    const note = consumeTranscript();
    await api("/api/decide", { id: p.id, choice, note });
    toast(`Recorded: ${choice} (${p.id})`);
    await refresh();
    const after = state.proposals.slice(prevIdx + 1).find(x => x.state === "open");
    const wrap = state.proposals.slice(0, Math.max(0, prevIdx)).find(x => x.state === "open");
    const nextOpen = after || wrap;
    if (nextOpen) {
      viewMode = "proposal";
      activeId = nextOpen.id;
      render();
    }
  }

  async function fileNewItem() {
    const text = consumeTranscript();
    if (!text && !quotedText) return toast("Highlight text in the document or speak/type a note first.");
    const res = await api("/api/new", { text, quote: quotedText });
    setQuote("");
    const pid = res.proposal ? res.proposal.id : "item";
    toast(`Filed new item (${pid})`);
    await refresh();
  }

  async function sendInstruction() {
    const text = consumeTranscript();
    if (!text && !quotedText) return toast("Speak or type a note first.");
    const p = currentProposal();
    const id = p ? p.id : "global";
    await api("/api/instruct", { id, text, quote: quotedText });
    setQuote("");
    toast(id === "global" ? "Sent to General" : `Sent note (${id})`);
    await refresh();
  }

  $("nav-read").addEventListener("click", () => { viewMode = "read"; activeId = null; render(); });
  $("nav-talk").addEventListener("click", () => { viewMode = "talk"; activeId = null; render(); });
  $("btn-reload-preview").addEventListener("click", () => { syncPreview(true); toast("Reloaded document"); });
  $("preview-frame").addEventListener("load", bindPreviewSelection);
  $("clear-quote-btn").addEventListener("click", () => setQuote(""));
  $("tab-inline").addEventListener("click", () => { splitMode = false; render(); });
  $("tab-split").addEventListener("click", () => { splitMode = true; render(); });
  $("mic-btn").addEventListener("click", () => toggleVoice().catch(e => toast(e.message)));
  $("clear-btn").addEventListener("click", () => { $("transcript").value = ""; setLivePartial(""); setQuote(""); });
  $("btn-accept").addEventListener("click", () => decide("accept").catch(e => toast(e.message)));
  $("btn-reject").addEventListener("click", () => decide("reject").catch(e => toast(e.message)));
  $("btn-skip").addEventListener("click", () => decide("skip").catch(e => toast(e.message)));
  $("btn-new-item").addEventListener("click", () => fileNewItem().catch(e => toast(e.message)));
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
    if (ev.repeat) return;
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
    if (viewMode === "proposal") {
      if (ev.key === " ") { ev.preventDefault(); toggleVoice().catch(e => toast(e.message)); return; }
      const p = currentProposal();
      const hasChoices = Boolean(p && (p.after || (p.variants && p.variants.length)));
      if (!hasChoices) return;
      if (ev.key === "1") decide("accept").catch(e => toast(e.message));
      else if (ev.key === "2") decide("reject").catch(e => toast(e.message));
      else if (ev.key === "s") decide("skip").catch(e => toast(e.message));
      else if (ev.key >= "3" && ev.key <= "9") {
        const idx = Number(ev.key) - 3;
        if (p.variants && p.variants[idx]) decide(p.variants[idx].key).catch(e => toast(e.message));
      }
    }
  });

  async function refresh() {
    try {
      state = await api("/api/state");
      selectDefault();
      render();
      updateVoiceUI(state.voice);
      if (viewMode === "read") syncPreview(false);
    } catch (_) {}
  }

  connectSSE();
  refresh();
  setInterval(refresh, 1500);
})();
