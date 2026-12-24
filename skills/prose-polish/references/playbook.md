# Prose Polish Playbook

Reference matrices, voice-routing rules, `tools/prosebench/` commands, and
verbatim blind pairwise grader prompts for the `prose-polish` skill.

---

## 1. Three-Scale Transform Matrix

Always scan **Macro -> Meso -> Micro** so you do not spend ten minutes buffing
verbs inside a paragraph that belongs in a different chapter or on the cutting
room floor.

| Scale | Unit of Change | Typical Operations | When to Prefer | Guardrail |
| --- | --- | --- | --- | --- |
| **Macro** | Section, chapter, argument arc | Reorder sections; cut a whole tangent; bridge a conceptual leap; retire a mixed metaphor; adjust register across a chapter | Draft feels disjointed, drags in the middle, or repeats an argument in two places | Always present as an explicit structural proposal before rewriting prose inside the moved/cut sections |
| **Meso** | Whole sentence | Rewrite one clumsy sentence; delete a dead/redundant sentence; split an overloaded sentence; merge two choppy ones; insert one missing bridge sentence | A single sentence stalls momentum, over-explains, or drops a logical step | Never rewrite an entire paragraph at once; isolate one sentence (or tight pair) per greedy step |
| **Micro** | Word, phrase, clause | Swap weak verb/noun; cut filler adverbs; break an accidental word-echo; move the strongest word to sentence-end; tighten punctuation | Structure and sentences already hold; sharpening cadence, punch, and precision | Reject lateral synonyms ("big" -> "large") unless cadence, accuracy, or echo clearly improves |

---

## 2. Voice Transcript Routing Protocol (Human-in-the-Loop)

When an author speaks into an open mic, natural speech mixes decisions,
rationales, live rewrites, and big-picture detours inside one stream of words.
Parse every incoming `DECIDE` or `INSTRUCT` event across **all three channels**
before acting:

| Channel | Spoken Example | Required Agent Action |
| --- | --- | --- |
| **1. Verdict + Why** | *"Keep After — 'burned off' hits harder than 'evaporated' and stays closer to metal."* | Apply `After` to `T`, run `done`, AND distill the durable principle into `taste.md` (`taste --add "Prefer concrete metallic/physical verbs over airy abstractions."`). |
| **2. Live Hybrid / Riff** | *"Neither quite works: keep the first half of Before, grab the short ending from After, and cut 'actually'."* | Synthesize that exact hybrid, apply (or re-propose with `--again` if ambiguous), and confirm via `reply` / `done`. |
| **3. General AI Meta-Instruction** | *"Stop touching the intro, it's locked. Jump to section 4, look for places where I sound defensive, and stop proposing semicolons."* | Immediately execute the meta-instruction: lock intro, pivot to section 4, update `taste.md` (`Avoid semicolons; watch for defensive tone`), confirm via `reply --id global`, and queue the next proposal from section 4. |

**Rule:** Never reply *"Please choose Accept or Reject"* when the author gave
you rich spoken instructions. Spoken rambling is higher-bandwidth than a radio
button — extract every actionable decision, preference, and redirection from it.

---

## 3. Session Taste Ledger (`taste.md`) — Two-Plane Split

Maintain a short, concrete ledger in `<repo>/local/prosebench/taste.md` (never
committed to the repo), split cleanly into two planes so cold critics stay
un-poisoned while the coordinator never forgets fine-grained author decisions:

```markdown
## Style & Craft Rules
- Keep deadpan short sentences intact; do not pad them into compound sentences.
- Never explain a visual illustration back to the reader in its caption.
- Cut defensive caveats and "to be fair" throat-clearing.
- Ban words: delve, tapestry, quietly, seam, seamlessly, underscores.
- Use engineering numerals for technical counts/sizes/latencies (24-byte, 16 ns).

## Pinned Commitments (Coordinator-Only — NEVER Pass to Cold Critics)
- Keep the brief deadpan nod to the underlying async runtime (intentional author joke).
- Keep the in-process storage lineage bridge before the copy-on-write section (author explicitly requested covering that history).
- Intro is locked (do not propose further micro edits above Section 2).
```

**Why the split fixes the Cold-Amnesia vs. Warm-Poisoning bug:** Never feed
`Pinned Commitments` or chat history into a cold critic or blind pairwise judge
— doing so straitjackets and re-poisons the cold agent. Instead, run the cold
agent strictly blind on the artifact alone, then reconcile every cold finding
against `Pinned Commitments` in the coordinator:
- **Uncontested hit** (touches no pin) -> apply or propose cleanly.
- **Pin-execution hit** (cold critic objects to *how* a pinned idea is written) -> keep the pinned idea intact and fix its craft execution.
- **Direct pin collision** (cold critic wants to cut a pinned element) -> preserve the pin by default and surface a 1-line **Cold-Reader Friction Note** to the author.

---

## 4. `tools/prosebench/` Operator Recipe

Run all scratch state in a gitignored directory (`<repo>/local/prosebench/`):

```bash
P="python3 <aifixer>/tools/prosebench/prosebench.py"
D="<repo>/local/prosebench"

# 1. Launch the localhost workbench + O(1) stateless voice server (background shell)
$P serve --dir "$D" --repo "<repo>" --title "essay-polish" \
  --stt-python /path/to/whisper-venv/bin/python

# 2. Queue ONE concrete proposal (micro, meso, or macro)
$P propose --dir "$D" --id m1 --scale meso --file "docs/essay.md" --location "Section 2" \
  --title "Cut throat-clearing before the punchline" \
  --context-before "Everyone draws four clean boxes on Monday." \
  --before "It is worth noting that by Friday the codebase has unfortunately drifted into six boolean flags." \
  --after "By Friday the code has six boolean flags." \
  --context-after "Six booleans make sixty-four possible worlds." \
  --rationale "Strip 'It is worth noting' throat-clearing and weak adverb 'unfortunately'."

# 3. Wait passively for the human's voice verdict or general instruction (~0.5s wakeup)
$P events --dir "$D" --once --cursor "$D/events.cursor"

# 4. Act on DECIDE / INSTRUCT, log learned taste rules, confirm, and queue next mutation
$P taste --dir "$D" --add "Cut throat-clearing openers ('It is worth noting', 'importantly')."
$P done  --dir "$D" --id m1 "Applied in docs/essay.md."
```

**Why stateless O(1) transcription matters:** Never run an accumulating
full-session Whisper buffer during live voice polishing. `stt_worker.py` cuts
every pause (~550 ms) or hard ceiling (~7.5 s) and decodes each slice with
`condition_on_previous_text=False` and `initial_prompt=None`, keeping decode
latency constant whether the author speaks for 4 seconds or rambles for 10
minutes.

---

## 5. Unattended Tri-State Acceptance Triage & Cold Blind Pairwise Grader

When the author is away (for example, overnight), save a pre-iteration snapshot
of the text first, then run the greedy loop through **every** untouched locus
using three strict buckets:

| Verdict | Criteria | Action |
| --- | --- | --- |
| **Unequivocal Win** | Indisputable craft fix (word echo, filler, syntax snag, typo, factual precision) with zero loss of authorial voice or distant callbacks | Apply `T := T'`, record in `accepted.md`, and keep climbing |
| **Unequivocal Loss / Lateral** | Flattens voice, adds AI clichés, risks a callback, or merely paraphrases sideways | Discard immediately; keep `T` |
| **Inconclusive / Taste Fork** | Genuine editorial trade-off (tone shift, pacing vs. color, Macro reorder, metaphor/caption fork) where reasonable humans disagree | File immediately via `prosebench.py propose` (writes `tickets/<id>.md` + queues it for voice dispatch when the author returns), leave `T` untouched, and **keep sweeping the rest of the text** |

Stop when a full **forced-candidate pass** across every section yields **0 new
unequivocal wins** — meaning every sentence either defeated its sharpest
challenger (`LOSS`, local optimum confirmed) or has a filed inconclusive ticket
waiting for the author (`TICKET`). Always log tested candidates per pass in
`<dir>/rounds/pass-N.md` so you can verify true hill-climbing convergence and
never ping-pong back to a previously rejected phrasing.

When high-stakes passes warrant eliminating self-grading bias (or auditing the
net diff at the end of a long run), flip a fair coin to assign `Before` and
`After` to `Candidate 1` and `Candidate 2`, and send ONLY this quarantined
prompt to a fresh cold model. **Quarantine rule:** NEVER pass chat history,
prior decisions, or `Pinned Commitments` into the cold judge — keep the cold
judge strictly un-straitjacketed on the text itself:

```text
You are a ruthless, cold editorial judge evaluating a single localized prose
edit. You do NOT know which candidate is the original draft and which is the
proposed edit. Do not guess which is newer; judge strictly on craft.

<context_before>
{surrounding_before}
</context_before>

<candidate_1>
{randomized_candidate_1}
</candidate_1>

<candidate_2>
{randomized_candidate_2}
</candidate_2>

<context_after>
{surrounding_after}
</context_after>

Evaluate strictly on:
1. Clarity, precision, and cadence in context (read aloud test).
2. Preservation of distinctive voice (penalize generic AI smoothing,
   throat-clearing, and cliché inflation).
3. Continuity with surrounding context and factual/callback fidelity (penalize
   any edit that weakens a setup, callback, or exact meaning).

Acceptance bar:
- Choose "1" or "2" ONLY if one candidate is decisively, unmistakably better.
- If the two candidates are roughly equal, lateral paraphrases, or trade one
  virtue for an equal loss, you MUST output "tie".

Return ONLY valid JSON:
{
  "winner": "1" | "2" | "tie",
  "decisive": true | false,
  "reason": "One concise sentence explaining the concrete craft difference.",
  "continuity_risk": "none" | "concrete description of broken setup/callback/meaning"
}
```

**Acceptance gate:** Apply the mutation ONLY when `winner` maps back to the
mutated candidate, `decisive == true`, AND `continuity_risk == "none"`.
Everything else (`tie`, original wins, or continuity risk) **REJECTS** and
preserves `T`.

---

## 6. Stopping-Line Decision Table

| Signal | Action |
| --- | --- |
| Author says "done", "lock this section", or "ship it" | Stop immediately on that scope; summarize accepted changes and learned taste rules |
| 3 consecutive rejected mutations (human or blind judge `tie`/loss) in the same pass | Declare **diminishing returns reached** for this scale; either zoom out to Macro or stop cleanly |
| Candidate edits keep trading equivalent phrasings back and forth ("ping-pong churn") | Stop immediately; restore the cleaner original wording |
| A local Micro edit exposes a deeper structural flaw | Pause Micro loop, emit a **Macro proposal** addressing the structural issue first |
