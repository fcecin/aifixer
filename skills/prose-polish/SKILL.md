---
name: prose-polish
description: >-
  Perfect an already-good text base through greedy, one-mutation-at-a-time
  hill-climbing with an explicit acceptance function: propose concrete Micro
  (word/clause), Meso (sentence rewrite/cut/insert), or Macro
  (structural/chapter/conceptual) mutations as Before/After diffs, grade each
  edit via either a human author speaking freely through a stateless O(1)
  real-time voice workbench (`tools/prosebench/`) or a cold blind randomized
  pairwise A/B judge, harvest "why" rationales into a live Taste Ledger, honor
  rambling general-purpose AI instructions mid-loop, preserve authorial voice,
  and stop cleanly at diminishing returns. Use when polishing essays, books,
  articles, READMEs, talks, or narrative docs that already have a strong draft
  — and refuse it for blank-page drafting or broken factual specs.
---

# Prose Polish

When asked to "polish" an already-good piece of writing, AI models fail in
three predictable ways:

1. **Blank-page vandalism (wholesale rewrite drift):** rewriting an entire
   essay in one pass, trading away five sharp original lines and the author's
   distinctive cadence to fix one clumsy clause, while smuggling generic AI
   smoothness into every paragraph.
2. **Ungraded lateral churn (missing acceptance function):** making subjective
   word swaps without comparing exact Before vs. After under a strict win bar,
   so the draft oscillates sideways or slowly loses punch.
3. **Micro-polishing a doomed paragraph (macro blindness):** tuning adjectives
   inside a section that actually needs to be moved, cut, or conceptually
   re-angled first.

Your goal is **monotonic greedy hill-climbing over a strong text base**: hold
the current best draft `T` sacred, propose ONE concrete mutation `T'` at a
time across three explicit scales (**Macro**, **Meso**, **Micro**), accept
`T := T'` ONLY when it clearly beats `T` under an explicit grader (human
voice-first workbench or cold blind pairwise judge), and compound the author's
taste across rounds.

**Separation of concerns (mechanics vs. craft):** `prose-polish` owns the
**optimization loop** (selecting fragments, comparing Before/After, gating
acceptance, tracking the Taste Ledger, stopping at convergence). For **what
those fragments want to be** — eliminating structural AI tells beyond banned
words (packaged riddle titles, symmetry metronomes, mic-drop section endings,
overheated emotional nudging, uniform historical parades, and keeping raw
engineering numeracy) — call the sibling craft library
[`literary-craft`](../literary-craft/SKILL.md) as a subroutine when generating
challengers `T'` or diagnosing why a passage feels flat.

## 1. Negative Gate (When NOT to run greedy polishing)

- **Require a working text base first:** Do NOT run greedy local mutation on an
  empty outline, a half-baked bullet dump, or a structurally incoherent first
  draft. Draft the piece cleanly first (or build the conceptual foundation via
  `metanarrative` for multi-lineage work), then enter `prose-polish`.
- **Never substitute style polish for factual accuracy:** Fix broken technical
  claims, dead links, or wrong code snippets before polishing prose cadence.
- **Macro before Micro:** Always run a quick **Macro scan** first (section
  order, missing transitions, cuttable tangents, conceptual arc) before
  spending rounds on word-level Micro mutations inside paragraphs you might
  soon move or delete.

## 2. Three Transform Scales

Classify every candidate mutation explicitly before presenting it:

1. **Macro (Structural / Conceptual Proposal):** Reordering chapters or
   paragraphs, re-angling an argument, inserting or removing a conceptual
   bridge, retiring a mixed metaphor, or cutting a tangent. Always propose and
   discuss Macro shifts explicitly — never stealth-restructure a draft while
   claiming to do copyediting.
2. **Meso (Sentence):** Rewriting one full sentence, cutting a dead sentence
   outright, splitting a bloated sentence or merging two choppy ones, or
   inserting a single missing bridge sentence.
3. **Micro (Word / Clause):** Swapping a weak verb or noun, cutting filler
   words, breaking a word-echo across adjacent lines, reordering a clause for
   end-weight, or tightening punctuation rhythm.

## 3. Greedy One-Mutation-at-a-Time Loop

For each step of the loop over current best text `T`:

1. **Sweep in tight section windows (Anti-Reverence / Forced-Candidate Rule):**
   Never skim a long essay in one giant block and wave paragraphs through as
   "already great." Work one section window at a time (roughly 10–25 sentences).
   You cannot declare a sentence at a local optimum by eye: to claim a sentence
   cannot be improved, you MUST actually **generate its sharpest concrete
   challenger `T'`** and compare `Before` vs. `After` head-to-head. Only keep
   `Before` *after* watching a concrete challenger lose or tie.
2. **Generate an atomic Before / After proposal `T'`:**
   - Show the exact unchanged **Before** excerpt and exact mutated **After**
     excerpt (word-level diff) plus 1–2 sentences of surrounding context so the
     grader hears the rhythm in place.
   - Add a 1-line diagnosis naming the concrete friction targeted (never vague
     "improved flow").
   - When taste genuinely forks, offer 2–3 tight competing variants (`A` / `B`
     / `C`) instead of guessing.
3. **Pass `T` vs. `T'` through the Acceptance Function (Grader):**
   - **Strict Win Rule:** Accept `T := T'` ONLY when `T'` clearly beats `T`.
     Ties, lateral paraphrases, and "different but not better" sidegrades
     **REJECT** and revert to `T` (or file as an **Inconclusive Ticket** if
     both variants carry a genuine trade-off).
4. **Multi-Pass Convergence & Audit Trail ("Move Furniture, Look Again"):**
   After completing a full pass across all sections, re-read the updated text
   fresh for Pass 2 (and Pass 3 if needed): clearing local clutter exposes
   cross-paragraph word echoes, cadence imbalances, and sharper cuts that were
   invisible earlier. Log every tested candidate (`WIN` / `LOSS` / `TICKET`)
   under `<repo>/local/prosebench/rounds/` and prevent ping-pong oscillation
   by never re-proposing an already-rejected variant. Stop only when a full
   forced-candidate pass yields **0 new unequivocal wins** (every remaining
   locus is either a defended local optimum or a filed inconclusive ticket).
   Run `tools/prosebench/prosebench.py xray <file>` between passes to surface
   close content-word echoes, long-sentence outliers, and banned AI-isms
   mechanically instead of relying on tired eyes.

## 4. The Acceptance Function (Dual Mode)

The grader is the core problem of polishing text. Support BOTH modes cleanly
without blurring them:

### Mode A — Human Author with Real-Time Voice (`tools/prosebench/`)

When the author is present, **the human ear is the gold-standard acceptance
function**. Drive the specialized local voice workbench
(`tools/prosebench/prosebench.py`, using stateless O(1) chunked transcription
that never accumulates audio or slows down while the author rambles):

- Start the workbench in a gitignored working dir (`<repo>/local/prosebench`),
  pass `--preview <rendered-html-or-md>` whenever a readable artifact exists so
  the author can read the live auto-reloading document inside the studio and
  highlight any passage to quote it straight into a voice note, push proposals
  (`propose`), and wake in under a second via `events --once --cursor`.
- **Support two-way human findings (`NEW <id>` + `Talk / General`):** Polishing
  is not only *AI proposes → human grades*. When the author spots something
  while reading and clicks **+ File New Item** (`NEW h-001 | quote=... | ...`)
  or talks in **Talk / General** (`INSTRUCT global`), treat it as top priority:
  reply directly or upgrade `h-001` (`propose --id h-001 --again ...`) with
  concrete Before/After mutations and variants, and rebuild any HTML preview so
  the embedded Reader auto-reloads in place.
- **Parse EVERY voice transcript into three active channels** (an open-mic
  ramble rarely stays inside a rigid binary checkbox — treat the full
  transcript as live editorial direction):
  1. **Verdict + Why:** Accept, reject, or pick a variant — AND extract the
     durable rule behind *why* the author picked it into the **Taste Ledger**
     (`taste --add ...`) so future mutations stop repeating rejected habits.
  2. **Live Hybrid / Riff:** If the author speaks a custom blend on the fly
     (*"keep the first half of Before, steal that verb from After, drop the
     last three words"*), synthesize and apply that exact blend directly.
  3. **General-Purpose AI Meta-Instructions:** If the author rambles broader
     orders (*"skip chapter 2, it's already done; let's talk about swapping
     chapters 4 and 5; stop suggesting colons; go check whether the intro
     contradicts the ending"*), execute those instructions immediately and
     confirm via `reply` — never ignore meta-instructions just because a
     specific diff was on screen.

### Mode B — Autonomous / Unattended Tri-State Loop (No Human at the Mic)

When running unattended while the author is away, **never stall on the first
judgment call and never gamble with the author's voice**. Route every candidate
mutation `T` vs. `T'` through a strict **three-way acceptance triage**:

1. **Unequivocal Win (`T' >> T`):** Objective, indisputable craft gain (fixing
   an accidental word echo, cutting clear throat-clearing or redundant filler,
   untangling a clunky syntax knot) with zero loss of voice, rhythm, meaning,
   or distant callbacks. **Apply immediately (`T := T'`), log it, and keep
   climbing** without waiting for a human.
2. **Unequivocal Loss / Lateral Noise (`T >= T'`):** Worse, flatter, generic
   AI smoothing, callback-risky, or a lateral synonym sidegrade. **Discard
   immediately** and keep `T`.
3. **Inconclusive / Taste Fork (`T' ? T`):** Two genuinely strong alternatives
   with a real trade-off (voice/tone choice, cutting a vivid detail vs.
   tighter pacing, Macro chapter/section move, framing shift) where two smart
   editors could reasonably disagree. **Do NOT guess and do NOT stop the run:**
   file it immediately as a Markdown ticket (`<dir>/tickets/<id>.md`) and
   queue it in `tools/prosebench/` via `propose`, then **move on to the next
   untouched locus** until the entire draft has been swept and only filed
   human-decision tickets remain.

- **Inline vs. Cold Judge Cost Calibration:** For clear objective Micro/Meso
  craft checks during a long unattended sweep, you may grade strictly inline
  to avoid spawning a cold process on every 3-word swap — reserving a **fresh
  cold blind randomized pairwise A/B judge** (randomly hiding which is `Before`
  vs. `After` in surrounding context) for high-stakes rewrites, final whole-diff
  sanity checks, or whenever self-grading bias might sneak in. Never self-approve
  a subjective taste call: if it is not an unequivocal win, file it as an
  inconclusive ticket instead.

## 5. Solving the Cold-Amnesia vs. Warm-Poisoning Paradox

Multi-pass editing hits a structural failure mode whenever you mix warm context
and cold review:

- **Warm context is poisoned:** The coordinator that worked through 30 rounds
  knows every fine-grained author decision, yet accumulates sunk cost,
  defensive attachment, and constraint clutter that blind it to its own
  synthetic ticks.
- **Cold agents are amnesic:** A fresh cold critic sees every synthetic flaw
  clearly, yet knows nothing about deliberate author choices (an intentional
  inside joke, a mandatory lineage bridge, a loved closing line) and blindly
  tries to delete them.
- **Dumping warm history into the cold agent re-poisons it:** Pasting long
  global rule files or chat history into a cold critic straitjackets it back
  into the warm agent's blind spots.

Solve both halves with the **Two-Plane Quarantine Protocol**:

1. **Keep the Cold Plane 100% Blind:** Hand cold critics and cold pairwise
   judges **ONLY the artifact** (plus the generic craft lens). Never pass chat
   history, prior rejections, or author pin-lists. Even learning that a cold
   reader stumbles over an intentional inside joke is useful diagnostic signal.
2. **Hold a Thin `Pinned Commitments` Section (Coordinator-Only):** Inside
   `<dir>/taste.md`, separate durable style rules from a tiny
   `## Pinned Commitments` section listing ONLY explicit, non-obvious author
   overrides (1 line each: *what is pinned + why it is intentional* — never
   bloated summaries or general vibes). Never pass this section to cold agents.
3. **Reconcile Cold Findings Through Three Buckets:**
   - **Uncontested Cold Hit** (touches no pin): cold eyes win — apply or
     propose the fix cleanly.
   - **Pin-Execution Hit** (cold critic flags *how* a pinned idea is written,
     such as a mandatory historical bridge rendered as a robotic roll call):
     **preserve the pinned element and fix its craft execution.**
   - **Direct Pin Collision** (cold critic asks to delete a pinned element):
     **keep the pin by default AND surface a 1-line Cold-Reader Friction Note**
     to the author so neither fine-grained intent nor honest cold feedback is
     silently lost.

## 6. Voice Preservation, Anti-Cliché Guard, and Stopping Line

- **Protect authorial voice:** Distinctive rhythm, dry humor, colloquial
  short-punches, and deliberate repetition are assets — never sand them down
  into sterile corporate prose or AI clichés (*"delve"*, *"tapestry"*,
  *"testament"*, *"quietly"*, *"seam"*, *"seams"*, *"beat"*, *"beats"*,
  *"seamlessly"*, *"elevate"*, *"underscores"*).
- **Use engineering numerals in technical prose:** Engineers read digits faster
  than magazine house style. Write `24-byte`, `100 MB`, `16 nanoseconds`,
  `64 worlds`, `seed 17`, `400 lines`, `1970s` rather than spelling technical
  counts, sizes, durations, seeds, or decades out like *Variety* or *The New
  Yorker* (keep ordinary idioms like *"one table"* or *"two worlds"* natural).
- **Never fabricate grading or transcripts:** Never claim a cold judge or human
  accepted an edit unless you actually ran that gate and read its output.
- **Diminishing-Returns Cutoff:** Stop polishing a section cleanly once
  candidate mutations stop producing decisive wins (e.g., 3 consecutive
  rejections or ties in the same pass, or the author signals done). A finished
  piece is ruined by over-polishing past the peak.

See [playbook](references/playbook.md) for the Three-Scale Transform Matrix,
Voice Transcript Routing Protocol, Taste Ledger template, Verbatim Cold Blind
Pairwise Grader Prompt, and `tools/prosebench/` operator recipes.
