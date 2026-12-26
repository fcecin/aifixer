# This Is Not It, Chief — Playbook

Field manual for the Missing-Pain Prosthetic: catching AI coordinate-system
errors before plowing (Mode 1) and auditing existing trees without falling into
corporate dogma or false cynicism (Mode 2).

---

## 1. False-Wall & Pain-Trigger Thresholds (Mode 1)

Use these concrete tripwires while building. Crossing a tripwire does not
automatically prove an approach is illegal — it forces an immediate **hard stop**
so you evaluate the root coordinate before writing hundreds of lines of glue:

| Signal You Notice While Typing | Typical AI Plowing Reflex | Root Question Before Writing Another Line |
| --- | --- | --- |
| Re-implementing >200 LOC of an owned sibling library's engine/driver/scheduler | "The ticket focuses on this repo, so I'll copy and adapt the whole loop here" | How many lines in the sibling library would expose the missing hook/seam (clock, transport, allocator)? Usually 10–30 LOC. |
| Adding a 2nd/3rd map, shadow ID table, or sync reconciler | "I'll add a reconciler + integrity checker + orphan cleaner so the maps stay aligned" | Why are there multiple incompatible coordinate keys at all? What single canonical representation makes drift impossible by construction? |
| Reaching for AST/bytecode rewriting, import hooks, macro DSLs, or reflection proxies | "Users won't have to pass a parameter or see the boilerplate!" | Is the boilerplate hiding a genuinely necessary invariant, or hiding a bad abstraction / avoiding a 15-line standard language primitive (`contextvars`, plain parameter, explicit handle)? |
| Building a watchdog/supervisor/GC solely to police leaks from your own abstraction | "Now the system is self-healing and all tests pass!" | If we drop the abstraction that creates the leak vector, do BOTH the abstraction and the watchdog disappear? |
| Inventing plugin meshes, multi-codec envelopes, or capability negotiators for 1 producer + 1 consumer | "Future-proofing cleanly!" | How many active implementations exist today? If `N = 1`, what direct typed call deletes all of this right now? |

---

## 2. Mid-Flight Refusal Memo Template

When Mode 1 trips, stop writing workaround code and emit this compact memo:

```markdown
### This is not it, chief — Mid-Flight Stop

- **Wall / Premise I'm about to plow around:** <exact hardcoded call, artificial repo fence, or awkward premise>
- **Estimated plowing tax if I keep going:** ~<N> LOC across <files/subsystems> (<duplication / reconcilers / shadow state / new failure modes>)
- **Root coordinate shift:** <exact 10–30 line upstream seam, canonical data layout, or dropped metaphor>
- **What vanishes if we take the shift:** <specific duplicate modules, hooks, tables, or failure classes that never need to exist>
- **Decision needed:** Can we apply the root shift (e.g., add the tiny seam to `<sibling/module>`), or is that boundary genuinely immovable?
```

---

## 3. Causal Removal Worksheet (Mode 2 Cold Audit)

When auditing a codebase cold, tabulate every substantial subsystem before
making any claim. Never judge by total LOC alone — judge by **why** the LOC
exists:

| Subsystem / File | LOC | Physics or Self-Inflicted? | Causal Parent (`Why does this exist?`) | If Parent Shifts, What Happens? |
| --- | ---: | --- | --- | --- |
| e.g. `wal_replay` | 650 | **Irreducible Physics** | Hardware torn writes, power loss, fsync ordering | **STAYS** — real world demands it |
| e.g. `frame_codec` (flat switch) | 580 | **Irreducible Physics** | 28 wire opcodes + zero-alloc bounds checking | **STAYS** — flat form is already minimal |
| e.g. `conn_pool` | 720 | **Hybrid (540 Physics / 180 Scar)** | Core pooling is real; 180 LOC implements fake universal `pause` vtable | **SHRINKS to 540** — drop forced vtable slot |
| e.g. `drift_reconciler` | 950 | **Self-Inflicted** | Split state across 4 differently keyed maps | **VANISHES** under single canonical ID grid |
| e.g. `dup_driver` | 1,400 | **Self-Inflicted** | Assumed "don't touch sibling library's 5 clock calls" (frozen in lint script) | **VANISHES** under 20-line upstream clock hook |

Compute the **Self-Inflicted Ratio** (counting the self-inflicted portion of
`Hybrid` rows as well as pure `Self-Inflicted` files, and noting if LOC caps
induced semicolon-packing that hides true volume):
- **0–15% self-inflicted:** Coordinate system is sound. Issue **"This IS it —
  real physics, leave it alone"** (plus any small local bug notes if relevant).
- **Isolated annex only (core coordinates clean):** Issue a **Surgical Split**
  — explicitly defend the real core so nobody "cleans it up" into enterprise
  theater, and target ONLY the self-inflicted annex.
- **Cross-cutting wrong coordinate (>30–35% self-inflicted) OR a whole
  load-bearing subsystem duplicated to dodge a tiny seam:** Issue **"This is
  not it, chief"** with the exact causal chain, dissolving coordinate shifts,
  AND an explicit **Protected Physics** section naming every dense core that
  must stay intact.

---

## 4. Anti-Dogma Clearance Checklist (Banning Culture-Poisoned Carpets)

Before publishing ANY finding, run every bullet through this veto list. **Delete
the finding** if the answer to any question is YES:

1. **Cosmetic / Assembly-Shame Veto:** Am I objecting only because a function is
   300–700 lines, uses explicit byte offsets / manual loops / a flat `switch`,
   or lacks OOP interfaces? → **VETO. Flat direct code is a feature, not a bug.**
2. **Corporate Best-Practices Veto:** Am I prescribing SOLID, Repository/Factory
   layers, DI containers, or splitting one cohesive file into 12 tiny files
   without deleting a single moving part or failure mode? → **VETO. Adding
   indirection without collapsing state space is anti-convergence.**
3. **Hard-Physics Veto:** Would a 20-year systems expert *still* have to write
   roughly this much careful state-machine/boundary code because of OS syscalls,
   concurrency memory models, crash durability, wire protocols, or math? →
   **VETO. Defend it explicitly as real physics.**
4. **Vague-Advice Veto:** Did I write *"simplify this"* or *"too complex"*
   without naming the exact upstream coordinate shift and the exact downstream
   machinery that disappears? → **VETO. Either find the exact shift or admit the
   current form is load-bearing.**
5. **Narrow-Scope Veto:** Did the user only ask for a localized bug fix or small
   PR review on a healthy codebase? → **VETO. Review the fix directly; do not
   hijack a 20-line PR with a rewrite manifesto.**

---

## 5. Cold Zoom-Out Audit Prompt Template

Use this prompt when spawning an independent, cold subagent or reviewer to audit
a freshly built repository or subsystem (quarantined from prior conversation
rationales and sunk-cost explanations):

```markdown
You are a cold, first-principles systems engineer auditing `<repo>` at
`<path-or-commit>`. Ignore how proud the README sounds and ignore how many unit
tests pass. Do NOT edit files.

Your job is NOT to check code style, SOLID compliance, or minor nits. Your job
is to answer ONE question: **Did this codebase pick the right coordinate system,
or did it plow thousands of lines around a false wall, ungrounded metaphor, or
self-inflicted assumption?**

Execute in order:
1. Restate the real physical job of this system in <= 2 plain sentences using
   ZERO of the repo's own jargon.
2. List every major module/subsystem with its LOC and classify it strictly as:
   - IRREDUCIBLE PHYSICS (real hardware/OS/protocol/concurrency/math necessity —
     explicitly PROTECT even if flat, dense, or large),
   - HYBRID (explicitly split X LOC physics vs Y LOC cross-cutting scar), or
   - SELF-INFLICTED / SPECULATIVE (exists to fight friction created by an earlier
     choice, duplicate a sibling library, reconcile split state, enforce a
     central-vtable bundling contract, or serve N=1 hypothetical generality).
   Check repo-local guardrail/lint scripts too in case they institutionalized a
   false wall or induced LOC-cap packing.
3. Run the 20-Year Human Pain Test: where would a brilliant engineer with zero
   boss yelling and zero tolerance for tedious glue stop typing and change the
   coordinate system?
4. Filter out ALL corporate "Clean Code" / "assembly shame" complaints (never
   penalize flat switches, dense low-level code, or lack of interfaces).
5. Deliver ONE verdict:
   - "This IS it — real physics, leave it alone" (if no major self-inflicted
     chain exists), OR
   - "Surgical Split" (explicitly protecting real physics modules while naming
     the exact coordinate shift for the self-inflicted modules), OR
   - "This is not it, chief" (exact wrong coordinate / false wall -> exact
     A -> B -> C causal chain -> exact root shift -> exact files/LOC that vanish).
```

---

## 6. Hand-Offs & Closed-Loop Stopping Line

- **First-pass clearance ("This IS it"):** Only valid when issued by a **cold**
  auditor who did not author the code. Stop immediately — do not invent findings
  to look thorough.
- **Small Mid-Flight Shift:** Take the root shift immediately (or get a 1-line
  owner yes/no if crossing a repo/API boundary) and resume building cleanly.
- **Large Post-Generation Shift (Mandatory Closed Dual-Critic Cold Loop):**
  1. Present the causal removal table and concrete coordinate-shift options to
     the owner. Once approved, execute the shifts (handing off multi-wave
     surgery to `architectural-convergence` when warranted).
  2. **Do NOT self-certify after surgery — and do NOT use a single combined
     "convergence verifier."** Cutting thousands of lines feels virtuous even
     when 25% of the remaining tree is still wrong coordinates, and a single
     combined verifier suffers from confirmation bias (reporting localized bugs
     while rubber-stamping the architecture).
  3. Launch **two fresh, quarantined, orthogonal hostile cold critics** (zero
     access to `git log`, postmortems, or prior rationales) over the tree on
     disk:
     - **Critic A — Hostile First-Principles Theorist:** Mode 2 Causal Removal
       Table, Anti-Dogma Shield, dead fields/variants, guardrail Goodharting
       (statement-packing, half-exported types), and doc-vs-code honesty.
     - **Critic B — Hostile Production Adversary / SRE:** Adversarial memory
       and FD cap bypasses, hidden `O(N²)` / unbounded-recursion stack bombs,
       callback re-entrancy, thread/shutdown UAF (note: custom or pooled
       allocators can blind `ASan`/`LSan` unless also exercised with system
       `malloc`), and 3-AM stuck-operation operability.
  4. **Stopping line:** You are done ONLY when **both** independent cold
     critics return clearance (**"This IS it — real physics, leave it alone"**
     + **zero critical/high soundness or operability defects**). Otherwise,
     treat the work as unfinished and loop again with fresh cold critics.
