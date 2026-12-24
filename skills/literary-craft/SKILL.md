---
name: literary-craft
description: Literary-technical prose craft library and subroutine for drafting, diagnosing, and elevating technical essays, books, talks, and narrative docs without synthetic AI-prose tells. Targets structural tells that word-ban lists miss (pre-chewed riddle titles and movie-trailer subtitles, binary antithesis and tricolon metronomes, TED-talk mic-drop section endings, overheated emotional nudging, equal-weight historical parades, and extended cartoon metaphors) while enforcing shop-floor engineering numeracy ("the 24-byte invariant") inside high-register literary syntax. Use standalone when drafting or reviewing serious technical writing, or as the craft subroutine called by `prose-polish` when generating and judging fragment-level mutations — and refuse it for terse operational specs, API tables, and incident runbooks.
---

# Literary Craft

Technical writing is a branch of the literary arts — the lineage of John McPhee
(*The Curve of Binding Energy*), Primo Levi (*The Periodic Table*), Tracy Kidder
(*The Soul of a New Machine*), Richard Feynman, Fred Brooks, and Jim Waldo. Its
power comes from pairing high-register literary syntax, restraint, and pacing
with **zero-apology engineering numeracy**.

This skill is a **craft library and subroutine**, not a workflow loop. Use it
standalone when writing or auditing an entire essay, book, or talk, or call it
from `prose-polish` whenever deciding what a sentence, paragraph, title, or
section actually wants to be.

## 1. Why Banned-Word Lists Fail

Banning 50 cliché words (`delve`, `tapestry`, `seam`, `quietly`, `calm`, `beat`) never
fixes AI prose. An RLHF-tuned model simply steps from its rank-1 predictable
token to its rank-2 predictable token while preserving the exact **structural
geometry** that human readers experience as **cringe**.

Anthropologically (Erving Goffman's dramaturgy), cringe is an involuntary social
alarm: the reader detects visible effort to manufacture an emotion that the text
has not earned. Removing trigger words while keeping packaged titles, symmetric
antitheses, and applause-line endings leaves the alarm ringing at full volume.

To fix the prose, operate on **structure, temperature, rhythm, attention, and
precision** — not just vocabulary.

## 2. The Nine Structural Laws

Apply these nine laws to any unit of prose — a single title, a disputed
paragraph, or a complete book. See [references/playbook.md](references/playbook.md)
for the full diagnosis matrix, 12 worked Before/After surgeries, and the cold
literary critique prompt.

### Law 1: Anti-Packaging (Refuse Pre-Chewed Significance)

Never tell the reader what to feel before line 1. Reject solved-riddle titles
(`The [Noun] That [Verbed Itself]`, `The Silence Between the Wires`) and
movie-trailer subtitles (`N years, M quests, ONE room`).

- A packaged title delivers a punchline up front and winks at its own irony.
- A literary title names a **plain object**, a **dry technical fact**, a **flat
  sequence of verbs**, or an **unresolved tension** (*Out of the Tar Pit*,
  *A Note on Distributed Computing*, *The Mythical Man-Month*, *Oranges*,
  *Send, Cancel, Sleep*). Let the body of the piece earn the weight.

### Law 2: Break the Symmetry Metronome (Rubato Over Grid)

LLM prose quantizes rhythm onto a rigid grid: repeated binary antitheses
(`Not X, but Y`; `It wasn't A, it was B`; `A had X. B had Y.`) and relentless
three-part tricolons (`X, Y, and Z`).

- One crisp antithesis in an essay is a diamond; eight in 2,500 words is a
  metronome. Cap explicit antithesis to **at most 2–3 earned moments per 2,000
  words**.
- Vary list arity deliberately (asymmetric pairs of 2, lists of 4, uneven
  clauses). Let sentences breathe with **rubato** instead of clicking shut like
  a briefcase on every period.

### Law 3: Kill the TED-Talk Mic-Drop Closer

Count how many sections end on a standalone 1-sentence aphorism pausing for
applause. When every section lands on a clever zinger, the essay reads like a
keynote deck instead of literature.

- At least **half of all sections** must end flat — on a concrete technical
  consequence, an un-glossed fact, a plain transition, or a slightly messy
  practical detail. Reserve the standalone closing line for the 1 or 2 turns
  that genuinely earned it.

### Law 4: Lower the Thermostat (Chekhov's Cold-Hand Rule)

When you want to move the reader, write colder. Anytime the narrator announces
how historic, profound, unsettling, or revolutionary something is (*"changed
everything"*, *"carried civilization on their backs"*, *"gives you chills"*),
authority drops and cringe spikes.

- State the cold physical fact next to the strange consequence at flat
  temperature. Trust the reader to supply the chill.

### Law 5: Unfair Attention (Refuse the Wikipedia Docent Parade)

Because an LLM has no body and no personal scars, it distributes polite,
equal-length 1-paragraph cameos to every historical figure and system in a
lineage. That uniform museum-docent politeness is a dead giveaway.

- Real authors are **unfair with their attention**: spend 300 words on the one
  mechanism, failure, or person that genuinely broke your mental model, and
  drop three famous names in a throwaway parenthetical — or cut them altogether.
  Uneven zoom proves a specific mind with real judgment is holding the pen.

### Law 6: Metaphor & Adjective Discipline (Orwell's Single-Strike Rule)

Never decorate a literal mechanic that is already vivid on its own.

- When a physical image genuinely illuminates an invisible mechanism, **strike
  once and walk away**.
- Never stretch a conceit into an allegorical diorama across three paragraphs
  (guards, passports, luggage, border crossings) and never repeat a clever
  metaphor just to prove structural symmetry.
- **Ban moralizing adjectives on technical nouns:** Do not slap virtue words
  (*"honest wires"*, *"humble queue"*, *"virtuous protocol"*) onto system
  components — name the actual mechanical property (`network semantics`,
  `fallible boundaries`, `typed ports`).
- **Ban stock non-domain props:** Never reach for generic industrial stakes
  (*"reopened a valve"*, *"derailed a train"*) inside a software narrative when
  a real software failure (double-charging a credit card, dropping a lock,
  stale async overwrite) hits closer to home.

### Law 7: The `24-byte` Invariant (Shop-Floor Numeracy & Zero-Context Precision)

Adopt *The New Yorker*'s ear for syntax, compression, and dramatic pacing —
while **explicitly rejecting** soft humanities copy-desk habits that sand down
engineering precision.

- Keep raw numerals, exact units, and real shop-floor artifacts intact:
  `24-byte`, `16 ns`, `100 MB`, `64 states`, `seed 17`, `SIGKILL`, `ENOMEM`,
  `400 lines`, and real code expressions (`if isClosing && !sending && retries < 2`).
- Never spell out `"twenty-four-byte"`, `"sixteen nanoseconds"`, or soften
  concrete system calls into vague literary paraphrases. Specificity is the
  opposite of cliché, and exact numeracy proves the writer still has grease
  under their fingernails.
- **Zero-Context Domain-Collision Check on Labels:** Never compress a caption,
  heading, or legend label so aggressively that a reader misreads it in another
  technical domain (e.g., labeling a statechart lineage `"tables"` reads like
  SQL database tables). Use two plain words (`state machines`, `statecharts &
  ports`, `network semantics`) over one ambiguous word.

### Law 8: Spiky Surprisal & Scene-Level Grounding

Good prose has uneven information density (Viktor Shklovsky's *ostranenie*):
plain, utilitarian sentences carrying heavy freight (`"The handle is 24 bytes."`)
alternating with abrupt drops down to one concrete, un-averaged scene or
observation nobody could produce by averaging summaries.

- Replace 30,000-foot montage (*"For decades, engineers struggled with..."*) with
  one exact failure, exact command, exact compiler line, or exact weird human
  moment.

### Law 9: Peer-to-Peer Status & Invisible Precision (Refuse the DevRel CTA)

When an essay claims the intellectual register of serious computing literature
(Brooks, Waldo, Lamport, McPhee, Levi), **never break the spell by recruiting
the reader at the finish line.**

- **Kill the DevRel CTA & Tutorial Collar-Grabs:** Never end a serious essay
  with *"Open an editor and type..."*, *"Go build your first..."*, or a
  fortune-cookie send-off. Avoid podcast-host imperatives (*"Now read X late at
  night"*, *"And remember:"*, *"Take a second with it"*). State the truth, set
  the glass on the table, and stop talking.
- **Invisible Precision Against Hostile Domain Referees:** An AI has no
  built-in credibility governor — it will step into a high-status lineage
  while misstating prior art, overclaiming guarantees beyond the README,
  dropping unqualified microbenchmarks, or erasing major contemporaries. Run a
  **strictly quarantined Hostile Domain Referee pass** (a senior specialist
  cross-checking the essay against the actual documentation and literature),
  separate **lethal factual holes** from **ivory-tower gatekeeping**, and patch
  every lethal hole **invisibly** — in plain, effortless prose with zero
  apologetic footnotes or clanking caveats.

## 3. Structural Cringe Audit (Pre-Ship Check)

Before calling any serious draft or polished piece finished, run six concrete
structural checks (not a synonym hunt):

1. **Title & Subtitle Check:** Does the title deliver a solved riddle or cute
   paradox? Does the subtitle read like a movie trailer? Replace with plain
   nouns, flat verbs, or an understated technical phrase (or drop the subtitle).
2. **Mic-Drop Ratio:** Count sections ending on a short standalone aphorism.
   Target **`<= 40%`** of sections. Flatten the rest into concrete landings.
3. **Symmetry Density:** Mark every `Not X, but Y` / `A had X; B had Y`
   antithesis and every 3-item list. Break repetitive tricolons and cut
   unearned antitheses down to `<= 2-3` per 2,000 words.
4. **Attention Histogram:** List every system or person introduced and their
   word count. If 5+ subjects get nearly identical 1-sentence or 1-paragraph
   biographies, cut half or zoom deeply into the 1–2 that actually matter.
5. **Numeracy, Thermostat & Metaphor Check:** Restore any spelled-out technical
   numbers (`24-byte`, `40 hours`, `6 flags`), delete self-congratulatory
   significance claims, and collapse any multi-paragraph metaphor back to a
   single strike (or literal mechanics).
6. **Status, CTA & Hostile Referee Check:** Strip any DevRel call-to-action
   ending or tutorial collar-grabs, and cross-check every historical claim,
   guarantee, and benchmark against the actual codebase/docs via a cold
   **Hostile Domain Referee** (see [references/playbook.md](references/playbook.md)).

## 4. Optional Post-Processing Loop: The Perfectionist Step (Sentence Problematization)

Fixed craft rules catch recurring structural tells, yet no finite checklist can
predict every subtle failure mode (epistemic mind-reading of a historical
figure, an accidental pop-culture pun, a domain-colliding noun, an unexamined
presumption, or a subtle sociological status slip). Because a language model
already holds deep knowledge of rhetoric, sociology, history, culture, and
engineering in its weights — knowledge that stays dormant during fluent
generation — use an **open-ended evocative loop** as an optional perfectionist
pass on flagship pieces:

1. **Step 1 — Unfiltered Hard-Read (Exhaustive Problematization):** Take one
   sentence at a time (in immediate context) and ask an unconstrained,
   open-ended question:
   > *"Hard-read this single sentence. List EVERY conceivable thing that could
   > be wrong with it — factually, technically, epistemically (mind-reading,
   > hidden assumptions), sociologically (status, smugness, register),
   > culturally (unintended puns or associations), structurally, or by reference
   > ambiguity — no matter how subtle."*
   Do not censor Step 1; its whole job is to wake up every dormant critique
   circuit in the model.
2. **Step 2 — Wake-Up & Surgical Triage (Anti-Paranoia Guard):** Read the full
   problematization with fresh eyes. Most items in Step 1 will be pedantic or
   paranoid noise — **discard them ruthlessly** so you never turn strong prose
   into timid, over-hedged legal disclaimers. Act ONLY on the rare genuine
   nerve Step 1 wakes you up to:
   - **Keep verbatim:** All objections are pedantic noise; leave the sentence
     untouched.
   - **Invisible micro-surgery:** Swap 2–5 words so the real crack disappears
     completely without losing cadence or showing defensive armor (e.g.,
     changing mind-reading *"because the chair never understood lock-free
     queues"* to *"after two costly regressions in the previous scheduler"*).
   - **Escalate:** If the surfaced crack exposes a genuine framing or taste
     fork, present the diagnosis and 2–3 tight options to the author.

The goal of the Perfectionist Step is **invisible justification**: every word
withstands scrutiny on sociology, technique, and domain truth — and none of the
scrutiny shows on the surface.

## 5. Subroutine Integration & Boundaries

### Calling `literary-craft` from Other Skills

- **With `prose-polish`:** `prose-polish` runs the mechanical loop (Macro / Meso
  / Micro selection, greedy acceptance gating, voice/blind A/B grading, Taste
  Ledger). Call `literary-craft` to diagnose *why* a candidate passage feels
  synthetic and to generate structurally superior challengers `T'` instead of
  lateral word swaps.
- **With `metanarrative`:** `metanarrative` builds the factual, non-linear
  pre-production World Bible. Call `literary-craft` when rendering finished
  essays, books, or talks out of that world so the prose lands with genuine
  literary restraint.

### Negative Gate — When NOT to Use `literary-craft`

- **Operational & Reference Artifacts:** Do NOT turn API reference tables, CLI
  `--help` text, error catalogs, PagerDuty runbooks, compliance checklists, or
  incident timelines into narrative literature. Keep them blunt, scannable, and
  copy-pasteable (Laws 4 and 7 still hold: flat temperature and exact numerals).
- **Ornate ≠ Literary:** Literary craft almost always **subtracts** theatrical
  flourish, adverbs, and cleverness. Never add archaic diction, lyrical padding,
  or fake gravitas.
- **Protect Authentic Human Eccentricity:** Never use these laws to iron out a
  human author's genuinely weird phrasing, dry joke, cranky aside, or personal
  rhythm. Target RLHF averaging ticks — preserve human fingerprints.
