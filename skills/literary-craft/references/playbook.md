# Literary Craft Playbook

Operational reference for `skills/literary-craft/SKILL.md`: structural diagnosis
matrix, twelve worked Before/After surgeries, theoretical lineage key, and a
verbatim cold literary critique prompt.

---

## 1. Structural Diagnosis Matrix

Use this table instead of a banned-word checklist whenever prose feels
synthetic, over-produced, or vaguely cringe-inducing.

| Structural Symptom | Root Mechanism | Concrete Surgery |
| --- | --- | --- |
| `The [Noun] That [Verbed Itself]` title | Pre-chewed irony (Barthes); solved riddle before line 1 | Name a plain physical object, flat verb sequence, dry unit, or open tension |
| `N years, M quests, ONE room` subtitle | Movie-trailer voiceover cadence | Rewrite as a flat subject line or delete the subtitle altogether |
| Repeated `Not X, but Y` / `A had X; B had Y` | RLHF symmetry metronome | Break parallel syntax; state what the thing *is* directly; keep `<= 2-3` antitheses per 2,000 words |
| Relentless 3-item tricolons (`X, Y, and Z`) | Quantized rhetorical grid | Shift to asymmetric pairs (2 items), concrete 4-item enumerations, or single vivid specifics |
| Every section ends on a 1-sentence zinger | TED-talk applause pause | Merge or rewrite >= 60% of section endings to land flat on a concrete consequence or fact |
| Editorializing importance (*"changed everything"*, *"gives you chills"*) | Overheated thermostat; Goffman status cringe | Delete the emotional verdict; place the cold fact beside the strange outcome |
| 5+ historical actors/tools each get 1 polite sentence | Wikipedia-docent uniform attention | Zoom deeply into 1–2 load-bearing cases; demote or cut the rest |
| Multi-paragraph allegorical conceit (guards, passports, smugglers) | Metaphor inflation | Hit the physical image once and drop it, or state the literal mechanism directly |
| Moralizing adjective on tech noun (*"honest wires"*) or off-domain prop (*"reopened a valve"*) | Cute personification / stock cliché | Name the actual mechanical property (`network semantics`, `fallible boundaries`) and use software-native stakes |
| Over-compressed legend/heading colliding with another domain (`"tables"` for statecharts) | Zero-context ambiguity | Spend two exact words (`statecharts & ports`, `state machines`) instead of one colliding word |
| DevRel call-to-action ending (*"Open an editor and type..."*) or tutorial collar-grabs | Status collapse from essayist to recruiter | Cut the CTA completely; end peer-to-peer on a concrete truth or quiet finality |
| Essay overclaims guarantees or misstates prior art vs. actual docs/history | Unverified register hubris | Run a quarantined Hostile Domain Referee against essay + README; seal lethal holes invisibly |
| `"twenty-four-byte"`, `"forty hours"`, `"out-of-memory condition"` | Soft humanities copy-desk smoothing | Restore shop-floor numerals and identifiers (`24-byte`, `40 hours`, `ENOMEM`) |
| 30,000-foot montage (*"For decades, teams struggled..."*) | Averaged summary prose | Drop straight into one concrete timestamp, compiler diagnostic, or failing expression |
| Smoothly sanded eccentric human draft | Over-helpful RLHF normalization | Revert lateral smoothing; keep the author's asymmetrical side-comments and rough edges |

---

## 2. Twelve Worked Before / After Surgeries

### 1. Title De-Packaging
- **Before:** *The Packet That Routed Itself: 40 years of networking, 5 forgotten papers, and the 12-line loop that changed everything.*
- **After:** *Drop, Retry, Timeout* — *(no subtitle, or: "On queue pressure, tail latency, and a 12-line routing loop.")*
- **Why:** Kills the solved-riddle title and movie-trailer subtitle. Three flat verbs let the narrative build tension instead of spoiling it.

### 2. Breaking the Antithesis Metronome
- **Before:** *It wasn't a hardware failure. It was a failure of imagination. The switch didn't lack bandwidth; it lacked manners. We hadn't built a fast network; we had built an efficient way to amplify silence.*
- **After:** *The NIC had 40 Gbps of headroom and zero dropped frames in the hardware counters. Every stall came from one lock held across a DNS lookup on the receive thread.*
- **Why:** Replaces three stacked `Not X, but Y` slogans with flat physical evidence.

### 3. Flattening a TED-Talk Mic-Drop Ending
- **Before:** *...and when the primary came back online, both nodes accepted writes for 11 seconds before noticing the epoch mismatch. / In distributed systems, silence is never golden.*
- **After:** *...and when the primary came back online, both nodes accepted writes for 11 seconds before the epoch check tripped, leaving 412 orders split across two diverging logs.*
- **Why:** Deletes the aphoristic bumper sticker and ends on the concrete damage (`11 seconds`, `412 orders`).

### 4. Cooling an Overheated Thermostat (Chekhov's Cold Hand)
- **Before:** *In a breathtaking leap that forever transformed modern computing and still sends shivers down every systems engineer's spine, the team wrote a simulator that could replay an entire cluster on one CPU core.*
- **After:** *Before writing the storage engine, they wrote a single-threaded simulator that unplugged the wall clock, the sockets, and the disks, drawing every failure from one 64-bit seed.*
- **Why:** Cuts every significance adjective. The actual engineering audacity hits harder at room temperature.

### 5. Breaking a Polite Wikipedia Parade (Unfair Attention)
- **Before:** *SQLite brought SQL into the process. Redis kept hot data in RAM. LMDB used copy-on-write B-trees with mmap. RocksDB scaled writes with LSM-trees and background compaction. Kafka popularized immutable append-only logs. Each solved one problem and left another.*
- **After:** *Most embedded stores hand you a choice between two different headaches: `mmap` gives you zero-copy reads until a corrupt page takes your whole process down with `SIGBUS`, while LSM compaction threads chew through write throughput right until they ruin your deterministic test clock. (SQLite dodges both by asking you to serialize your in-memory graph back into SQL text on every turn.)*
- **Why:** Drops the equal-weight museum roll call and focuses unfairly on the two mechanical trade-offs the reader actually needs to feel.

### 6. Collapsing an Extended Metaphor Diorama (Single-Strike Rule)
- **Before:** *Think of each process boundary as a customs checkpoint. Every message carries a stamped passport, and the border guards inspect every suitcase before waving it through. Smuggling a raw pointer in your carry-on triggers an immediate arrest at the gate.*
- **After:** *The compiler rejects any `ref`, pointer, or closure in a port signature. If a value cannot be copied cleanly by value, the build stops.*
- **Why:** Literal mechanics are sharper and shorter than four sentences of airport-security theater.

### 7. Enforcing the `24-byte` Numeracy Invariant
- **Before:** *Passing a hundred-megabyte payload across three threads moves only a twenty-four-byte handle — three machine words — in roughly sixteen nanoseconds, avoiding an out-of-memory condition under heavy load.*
- **After:** *Passing a 100 MB payload across 3 threads moves only a 24-byte handle — 3 machine words — in roughly 16 ns, without triggering `ENOMEM` under load.*
- **Why:** Restores shop-floor engineering precision without sacrificing literary cadence.

### 8. Dropping From Montage to Scene-Level Grounding
- **Before:** *For years, developers struggled to keep complex state machines clean as requirements evolved over a sprint, often ending up with fragile boolean logic.*
- **After:** *On Monday someone draws four boxes on the whiteboard: Idle, Connecting, Connected, Closing. By Friday the guard reads `if isClosing && !sending && retries < 2`, and 6 booleans have quietly opened 64 possible worlds.*
- **Why:** Concrete timeline, real whiteboard, real ugly conditional expression.

### 9. Breaking the Rule-of-Three Tricolon Habit
- **Before:** *The parser must be fast, predictable, and safe. Its errors should be clear, actionable, and concise. Its grammar stays small, orthogonal, and easy to learn.*
- **After:** *The parser runs in linear time without backtracking. When input fails, it prints the exact byte offset and the two tokens it would have accepted.*
- **Why:** Breaks three consecutive 3-adjective triplets into concrete, asymmetric guarantees.

### 10. Letting One Uneven Detail Carry Human Presence
- **Before:** *The legacy protocol was overly complex, poorly documented, and difficult to maintain in production environments.*
- **After:** *The wire format had 14 optional header flags, three of which were marked "reserved for future use" in 1998 and checked by a single billing script nobody dared turn off.*
- **Why:** A real human who actually debugged the system remembers the 1998 billing script; an averaged summary says "difficult to maintain."

### 11. Refusing Literary Flourish Where It Does Not Belong (Negative Gate)
- **Bad "literary" rewrite of a failover runbook:** *When the primary falls silent in the dead of night, wait thirty heartbeats before summoning the replica to take the crown.*
- **Correct operational prose:** *If primary health checks fail for 30 s consecutively, verify replication lag (`pg_stat_replication`) is `< 16 MB`, then run `pg_ctl promote -D /var/lib/pg/data`.*
- **Why:** Runbooks, CLI errors, and API specs need flat, scannable precision — zero storytelling.

### 12. Protecting Authentic Author Eccentricity
- **Author's draft:** *I hate ORMs in the specific, petty way you hate a coworker who always reorganizes the dishwasher after you already loaded it. Sure, the plates come out clean, mostly, except now my mug is melted on the bottom rack.*
- **Bad AI "polish":** *ORMs often introduce subtle impedance mismatches that obscure underlying SQL behavior and create unexpected performance regressions.*
- **Correct intervention:** Leave the author's voice intact; fix only genuine friction (e.g., trim a stray repeated word if any) and never sand personality into textbook neutrality.

---

## 3. Theoretical Lineage Key (Why Each Principle Works)

| Thinker / Master | Core Operational Lesson |
| --- | --- |
| **Viktor Shklovsky** (*ostranenie*, 1917) | Predictable phrasing goes invisible; spike surprisal with concrete, un-averaged perception. |
| **Erving Goffman** (*dramaturgy*, 1959) | Cringe is the detection of visible effort to stage an unearned reaction. Lower the effort; raise the evidence. |
| **Roland Barthes** (*Mythologies*, 1957) | Pre-packaged cleverness tells the reader what to feel in advance; let raw detail signify on its own. |
| **Anton Chekhov** | "When you want to touch the reader, write colder." Flat temperature amplifies real stakes. |
| **George Orwell** (*Politics and the English Language*, 1946) | Prefer literal precision over stale figurative cartoons; if a metaphor earns its place, strike once. |
| **John McPhee** (*The Curve of Binding Energy*) | Structural architecture + exact physical units + unhurried, asymmetric rhythm = enduring technical literature. |
| **Primo Levi** (*The Periodic Table*) | Laboratory weights, chemical failures, and unadorned craft become world literature without softening a single technical fact. |
| **Tracy Kidder** (*The Soul of a New Machine*) | Real engineers, real microcode, real stakes — never patronize the shop floor or translate it into fog. |
| **Jim Waldo / Fred Brooks / Richard Feynman** | Understatement (*"A Note on..."*), ugly honest units (*"man-month"*), and spoken clarity beat grandiosity every time. |

---

## 4. Cold Literary Critique Prompt (Verbatim — Strictly Quarantined)

Hand any finished draft to a cold reviewer with **ONLY the draft text** —
**NEVER** pass chat history, accumulated session constraints, or author
pin-lists (dumping warm constraints into a cold critic re-poisons its judgment;
instead, let the coordinator reconcile the cold report against any pinned
author commitments afterward):

```text
You are a ruthless literary-technical editor (in the tradition of John McPhee,
Tracy Kidder, and George Orwell — someone who also reads raw code and system
metrics). Read the draft below cold. Do NOT give me a list of banned words or
generic compliments. Audit ONLY structural and craft flaws:

1. Title & Subtitle Packaging: Does the title or subtitle feel like a solved
   riddle, cute paradox, or movie trailer? If so, propose 3 plain, deadpan,
   non-packaged alternatives.
2. Symmetry Metronome: Quote every `Not X, but Y` / `A had X; B had Y`
   antithesis and every 3-item tricolon cluster. Flag where the rhythm becomes
   mechanically predictable.
3. Mic-Drop Closers: List the final sentence of every section. Compute the
   ratio of standalone aphoristic punchlines. Identify which ones should be
   flattened into concrete facts or cut.
4. Thermostat Spikes: Quote every phrase where the narrator nudges the reader
   to feel awe, chills, or historical grandeur instead of letting facts speak.
5. Attention Symmetry: Flag any "museum parade" where 4+ people or tools get
   identical polite 1-sentence biographies. Recommend which 1–2 deserve real
   scene-level ink and which should be cut or demoted.
6. Metaphor Inflation: Flag any metaphor stretched past a single strike or
   decorating a mechanic that is sharper stated literally.
7. Shop-Floor Numeracy: Flag any spelled-out technical count/measurement
   ("twenty-four-byte", "forty hours") or softened system term that should be
   restored to crisp engineering notation (`24-byte`, `40 hours`, exact symbol).
8. Authentic Peaks: Name the 2–3 sentences that already read like genuine
   human literature — mark them DO NOT TOUCH so edits never flatten them.
```

---

## 5. Hostile Domain Referee Prompt (Verbatim — Invisible Precision Gate)

Before publishing an ambitious technical essay that claims a seat in a major
historical lineage, hand **BOTH the essay AND the actual technical README /
limits specification** to a strictly quarantined cold specialist referee:

```text
You are a ruthless senior referee (35 years on top journal and conference
program committees in this exact discipline). You have the essay AND the actual
technical specification/README side by side. Do NOT be polite. Audit across:

1. Historical & Prior-Art Errors: Every factual mistake about prior systems,
   tools, or papers, and any towering contemporary cousins erased to make the
   essay's thesis look inevitable.
2. Essay vs. Reality Gaps: Every place where the prose implies a stronger
   guarantee (isolation, verification, fault injection, determinism, coverage)
   than the README/code actually enforces.
3. Unqualified Numbers: Every microbenchmark, throughput claim, or simulation
   metric missing workload, hardware, or scope qualifiers.
4. Register & Hubris: Every spot where confident craft curdles into Whig
   history, unfair caricatures, or a DevRel call-to-action ending.
5. Two-Column Verdict: Separate every finding into:
   - A. GENUINELY LETHAL (factually wrong or contradicted by the README — seal
     invisibly inside plain prose so hostile experts have zero leverage)
   - B. PURE GATEKEEPING / SNOBBERY (demanding a formal journal paper from a
     10-minute essay — ignore and keep your nerve).
```

---

## 6. The Perfectionist Step (Verbatim Sentence-Problematization Prompt)

Run this optional post-processing pass sentence-by-sentence on flagship essays
after macro structure and factual accuracy are settled. Its power is
**evocative**, not taxonomic: instead of a giant brittle checklist, it asks one
wide-open question that activates the model's full latent world knowledge, then
filters through strict editorial restraint:

```text
Hard-read the single target sentence below in context.

Step 1 — Exhaustive Problematization (unfiltered):
List EVERY conceivable thing that could be wrong with this sentence across any
dimension: factual/historical accuracy, technical exactness, epistemic reach
(mind-reading, unearned certainty, hidden assumptions), sociology/register
(status drop, smugness, preaching, recruiting), unintended puns or cultural
associations, ambiguous pronouns/antecedents, domain collisions, or rhythm.
Include subtle objections.

Step 2 — Wake-Up Triage (strict anti-paranoia restraint):
Read your own list from Step 1 and discard every pedantic, nitpicky, or
over-defensive item. Identify ONLY the 0–1 genuine, load-bearing flaw (if any)
that an unusually sharp reader would actually wince at.
- If none is genuinely real: output VERDICT: KEEP.
- If a genuine flaw exists: output VERDICT: SURGERY with a 2–6 word invisible
  fix that removes the flaw without losing voice, adding hedges, or showing
  defensive armor.
- If it exposes a real framing/taste fork: output VERDICT: ESCALATE with 2–3
  crisp options.
```

**Worked example:**
- **Target:** *"The vote was quick and slightly unfair, because the committee chair never understood lock-free queues."*
- **Step 1 surfaces:** (1) Epistemic mind-reading — asserts what the chair failed to understand inside their own head; (2) slightly broad *"quick"*; (3) slight moralizing in *"unfair"*.
- **Step 2 wake-up triage:** Items 2–3 are pedantic noise (cutting them flattens human voice). Item 1 is a **real epistemic crack**.
- **Invisible surgery:** *"The vote was quick and slightly unfair, **coming two months after a lock-free bug took down the release**."* — mind-reading gone, rhythm preserved, grounded in observable fact with zero defensive hedging.

