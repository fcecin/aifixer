# Metanarrative Playbook

Pre-production matrices, premature-rendering smell tables, anti-teleology
checks, and verbatim cold-audit prompts supporting `SKILL.md`.

## 1. Six-Layer Pre-Production Bible Matrix

| Layer | Core Artifact | What Belongs Here | What Is Strictly Forbidden Here |
| --- | --- | --- | --- |
| **1. Lineages** | `lineages/<stream>.md` | Independent history, real motivating problem, key breakthroughs, exact physical ceiling hit | Mentioning the target creation; teleological "they almost got it" framing |
| **2. Factions & Theses** | `factions/theses.md` | Steelmanned opposing camps, each camp's core truth, genuine unresolved trade-offs | Strawman caricatures, sneering tone, fake consensus |
| **3. Scars & Artifacts** | `scars/vault.md` | Concrete failure modes, operational war stories, real numbers, forgotten pioneers, constraints | Abstract buzzwords without physical failure mechanics |
| **4. Nexus & Collisions** | `nexus/collisions.md` | Directed causal edges between lineages, why ceilings collided, exact intersection occupied by the target creation | Forced chronological linearity; claiming destiny or inevitability |
| **5. Living Lexicon** | `lexicon/grammar.md` | Canonical nouns, action verbs, 1:1 drawable physical shapes, retired/banned words with reasons | Unvisualizable abstractions, synonym soup, shifting metaphors across scenes |
| **6. Boundaries & Counter-Evidence** | `boundaries/edges.md` | Exact places where rival tools, older paradigms, raw lower layers, or simpler patterns win | Cult universalism, hand-waved caveats, marketing disclaimers |

**Negative Gate (When to Refuse a World Bible):** If the subject is a narrow
single-purpose utility, routine service, bugfix release note, or straightforward
API with no colliding multi-lineage tensions, **refuse** pre-production
worldbuilding and write concise, honest direct documentation instead.

## 2. Premature-Rendering & Lore-Sprawl Smell Catalog

| Smell Seen in Draft Work | Typical Band-Aid (Wrong) | Structural Metanarrative Move (Right) |
| --- | --- | --- |
| Every chapter ends with "...and then our project finally solved it!" | Tone down adjectives and add "in fairness" filler lines | Evict the target project from all Lineage Dossiers; enforce the Redaction Test and isolate synthesis inside `nexus/collisions.md` |
| Cold test answers sound like a glossy pitch deck or list of 7 features | Add "be conversational and avoid marketing tone" to the system prompt | Replace finished narrative essays with raw pre-production dossiers, scars, and steelmanned faction tensions so depth drives tone naturally |
| Prior eras (C++, RPC IDLs, DI, SQL, actors, dynamic systems) read like dumb detours | Delete the history section to avoid offending readers | Write an explicit Steelman Quota card for every camp: name the exact truth they got dead right and what still survives from it |
| Different sections call the same force by four conflicting metaphors | Pick one metaphor in the introduction and leave old terms elsewhere | Build `lexicon/grammar.md` with one drawable shape per force + an explicit retired/banned term table, and sweep every cutaway |
| Specialists from different tribes bounce off a rigid Chapter 1 -> Chapter 8 ramp | Add a "TL;DR" box at the top of Chapter 1 | Map non-linear `entry_paths.md` traversals so each tribe enters through its own scar and crosses 2–3 real nexus edges |
| Frontier model gives great answers on the corpus, so team ships GPU fine-tuning immediately | Fine-tune a small model on unverified prose essays and debug hallucinations after training | Run the Weak-Model Falsification Gate on the raw World Bible first; fix upstream dossier, lexicon, and boundary gaps before touching GPUs |
| Team writes 50 tangential trivia dossiers (1950s history, minor anecdotes) for six weeks without testing a single slice | Keep adding dossiers until the world feels "complete" | Stop lore expansion immediately; cut ONE bounded 5% slice and run a cold-model + human falsification pass to expose real gaps |
| New insight contradicts an earlier written essay | Quietly patch that one paragraph in the essay (live retcon) | Update the underlying World Bible node and audit all connected nexus edges so every future cutaway stays consistent |
| After cold auditing, the rendered story reads like a defensive corporate manual or legal compliance paper full of disclaimers and internal false starts | Ask the same audit-heavy session to "make it punchier" | Separate Vault Rigor from Cutaway Voice: keep caveat matrices and dead-end prototype logs in the World Bible / reference manual, and render the human story in a clean-slate session with heroes, stakes, braided historical quests, zero apologies, and zero AI-isms (*"calm"*, *"earns its keep"*, *"load-bearing"*) |

## 3. Iterative Pre-Production & Falsification Loop (Four Steps)

1. **Gate the scope first:** Confirm the subject actually sits at a
   multi-lineage nexus (pass the Negative Gate; refuse for mundane utilities).
2. **Build the minimal viable World Bible (v1):** Draft concise, dense,
   zero-fluff v1 files across all six planes — enough real gravity to pass the
   Redaction Test and Steelman Quota without spiraling into lore paralysis.
3. **Run the Weak-Model Falsification Gate:** Feed *only* the World Bible (no
   source repo, no grading rubric) to the weakest cold model available across
   5–6 hostile/cross-lineage personas. Grade strictly for:
   - Non-linear entry & causal edge bridging
   - Visual/verb consistency (zero metaphor drift, zero raw API dumps)
   - Genuine steelmanning of prior schools
   - Explicit boundary honesty (no cult overclaims)
   - Zero brochure gravity (feels visited, not sold)
4. **Repair the World, then cut slices clean-slate:** Fix every failure mode at
   the pre-production layer (dossier, faction, scar, collision, lexicon, or
   boundary), re-run the cold weak model until the bar clears, and only *then*
   project finished cutaways (reference manuals, talks, interactive 2D/3D
   worlds, or specialist corpora). For **human-facing narrative stories**, pass
   only the verified facts, heroes, stakes, and natural boundaries into a
   **clean-slate storytelling session** (Prompt C below) so audit compliance
   gravity never smothers narrative energy.

## 4. Verbatim Cold Prompts

### A. Cold Metanarrative Architecture Audit Prompt

```text
You are conducting a cold Pre-Production & Metanarrative Audit of the world
corpus / conceptual foundation below.

Quarantine rules: evaluate ONLY the material provided. Do not invent claims,
external history, or test runs you did not execute.

Audit across six lenses:
1. Premature Rendering vs. Pre-Production: Are these independent world-bible
   artifacts, or thinly disguised promotional essays with teleological gravity?
   Apply the Redaction Test: if the target creation's name is removed from each
   lineage/faction document, does it still stand as honest, compelling history?
2. Steelman Integrity: Does every rival school or prior era receive its
   strongest possible voice and explicit preserved insight, or are predecessors
   flattened into strawman stepping stones?
3. Nexus & Non-Linearity: Are independent lineages connected via real causal
   collisions and multiple tribe entry paths, or forced into one artificial
   linear narrative?
4. Lexicon & Visual Grammar: Does every core concept map to one consistent,
   drawable physical force and clean verb set, with conflicting/retired terms
   explicitly retired?
5. Boundary & Counter-Evidence Honesty: Are non-goals, failure modes, and cases
   where older/simpler tools win documented with the same rigor as strengths?
6. Scope Calibration: Is the world either under-built (brochure backdrop) or
   bloated with unfocused encyclopedic trivia (lore paralysis)?

Output four sections:
- Redaction & Teleology Findings (exact passages with brochure gravity)
- Missing Collisions, Scars, or Steelmans
- Lexicon & Boundary Repairs
- Readiness Verdict: READY_FOR_WEAK_MODEL_GATE | NEEDS_WORLD_REPAIR | CUT_FIRST_SLICE_NOW
```

### B. Weak-Model Falsification Gate Prompt

```text
You are a cold presenter/teacher who has ONLY absorbed the pre-production world
files provided below. You have no access to any source repository, API docs, or
grading rubric.

Answer each skeptical listener's question in plain spoken chalkboard cadence:
- Enter through the listener's own lineage or scar tissue before introducing
  new vocabulary.
- Use consistent physical shapes and verbs from the lexicon; do not dump raw
  API tables unless explicitly asked.
- Respect rival traditions honestly and state exact boundaries where simpler or
  older tools still win.
- Do not open with filler praise or promotional hype.
```

### C. Clean-Slate Story Cutaway Prompt (Human Narrative Rendering)

```text
You are writing a vivid, human long-form story for tired, experienced
practitioners — NOT a technical manual, compliance paper, or marketing pitch.

Rules:
- Open with a concrete, high-stakes human scene in the first paragraph.
- Retell the parallel historical quests through real heroes, concrete stakes,
  and dramatic momentum before landing the convergence cleanly.
- Stay 100% faithful to the verified technical facts and code snippets supplied
  below, without inventing features or syntax.
- Do NOT include internal prototype false starts, apologetic disclaimer tables,
  or bureaucratic caveats; weave real scope boundaries naturally as crisp
  architectural clarity.
- Avoid hollow promotional buzzwords and AI clichés ("calm", "calm paper",
  "earns its keep", "load-bearing", "quietly", "seamless", "game-changer").
```
