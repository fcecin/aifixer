---
name: this-is-not-it-chief
description: >-
  Act as a missing-pain prosthetic and coordinate-system detector for AI-authored
  software, working both mid-flight (refusing to plow hundreds of lines around an
  artificial wall or wrong premise) and cold on an existing codebase (forest-for-
  trees zoom-out beyond green tests). Separates irreducible domain physics (which
  it explicitly protects even when dense or large) from self-feeding causal chains
  of glue and workarounds, while strictly banning culture-poisoned corporate
  "best practices" dogma and cosmetic "assembly shame" critiques. Outputs either a
  concrete coordinate shift that makes whole subsystems vanish or an explicit
  "This IS it — real physics, leave it alone" clearance. Refuse for narrow
  localized bug fixes, pure style/formatting nits, or purely behavior-preserving
  file tidying on an already-sound design.
---

# This Is Not It, Chief

Humans rarely discovered minimal, mathematical software architectures out of
moral purity. They discovered them through **cognitive pain**: an extreme
intolerance for writing and holding thousands of lines of tedious glue in their
head. When a strong engineer faces 1,500 lines of adapter machinery just to get
around a slightly wrong premise, their brain revolts and refuses to keep typing
— forcing them upstream to find a better coordinate system.

AI models feel **zero pain**. Hand a model an artificial boundary (*"don't touch
module X"*), an unexamined metaphor (*"everything is a virtual device"*), or an
awkward initial data layout, and it will happily plow 4,000–25,000 lines straight
through the wall, write 200 passing unit tests proving its own scar tissue is
internally consistent, and author polished documentation defending the detour.

`this-is-not-it-chief` is a **Missing-Pain Prosthetic** and **Missing-the-Point
Detector**. It enforces a purely technical **Form = Function** standard: not
*"does this look pretty by textbook corporate style?"*, but *"did we pick the
right coordinate system for the real problem, or does half this codebase exist
only to fight friction invented by our own earlier choices?"*

## Negative Gate — When NOT to Use This Skill

Refuse to launch a coordinate-system crusade when:
- The task is a narrow, localized bug fix, security patch, or small PR review on
  an otherwise healthy codebase (use `real-world-problem-solver` and review the
  diff directly).
- The underlying coordinate system is already sound and the user only wants
  strictly behavior-preserving internal cleanup or file decomposition (use
  `pure-refactor-loop`).
- The goal is verifying local boundary wiring, opt-in flags, or billing/GC
  invariants on a bounded feature (use `design-coherence-review`).
- The user wants a full pre-release multi-axis stress test, benchmark audit, or
  SemVer checklist (use `premise-audit` / `release-refiner`).
- The task is prose, essay, or documentation writing (use `literary-craft` or
  `prose-polish`).

## The Two-Objection Split (Anti-Dogma Shield)

Before raising ANY objection, filter it through the two-objection split. **Ban
Objection 1 completely; enforce Objection 2 ruthlessly:**

1. **Objection 1 — Culture-Poisoned Carpets (FORBIDDEN):**
   - *"Assembly shame"*: rejecting blunt, flat, low-level, or repetitive-looking
     code because it feels "ugly" or "looks like generated assembly."
   - Corporate dogma: demanding SOLID interfaces, factory hierarchies,
     dependency-injection frameworks, tiny file caps, or "never write a 300-line
     `switch`" when the flat code directly expresses the domain with zero
     wasted moving parts.
   - Raw LOC allergy: assuming 4,000 lines is automatically bloated without
     checking whether the domain itself has irreducible state-machine, hardware,
     protocol, or crash-recovery complexity.
   - **Rule:** If rough-looking flat code sits in the right coordinate system,
     **defend it explicitly and leave it alone.**
2. **Objection 2 — Pure Technical Form = Function (REQUIRED):**
   - Does a substantial chunk of the codebase exist *solely* to reconcile drift,
     duplicate an adjacent library, translate between invented ID spaces, or
     police edge cases created by an earlier self-imposed choice?
   - Would changing one upstream assumption, seam, or data representation make
     entire subsystems, shadow lifecycles, or failure classes cease to exist?

## Mode 1 — Mid-Flight Refusal (Stop Before Plowing)

Run this live instinct *while designing or writing code*, BEFORE spending
hundreds of lines plowing around friction. **Stop typing immediately** if you
catch yourself about to do any of the following:

- **False-Wall Plowing:** Writing >200–300 lines of adapter, wrapper, or
  re-implementation glue solely to avoid adding a ~10–30 line hook/seam to an
  owned sibling library, internal module, or upstream interface — including
  when a self-authored lint/guardrail script has frozen that fence in place.
- **Shadow Runtime Duplication:** Re-implementing an existing scheduler, retry
  engine, driver, serializer, or state machine because the real one hardcodes
  one dependency (such as a clock, allocator, or transport).
- **Clever Plumbing to Dodge a Simple Seam:** Building an AST/bytecode rewriter,
  custom import hook, source-map patcher, reflection proxy, or macro DSL to
  avoid passing one explicit argument or using a standard language primitive
  (such as thread-local / context-local storage or a plain struct parameter).
- **Self-Feeding Defense Layers:** Adding a manager, watchdog, reconciler, or
  orphan garbage collector to clean up leaks/drift created by an abstraction you
  just invented five minutes ago.

**Mid-Flight Action:** Do NOT silently plow through the wall. Pause and emit a
terse **Refusal Memo** (`This is not it, chief`) containing:
1. **The Wall / Premise:** What constraint or choice you are about to work around.
2. **The Plowing Cost:** The concrete machinery/LOC you would have to build and
   maintain if you kept going.
3. **The Root Coordinate Shift:** The exact small upstream seam, native
   primitive, or dropped assumption that dissolves the work.
4. **Confirmation Gate:** If the wall might genuinely be immovable (e.g., frozen
   third-party binary or hard organizational contract), ask the user to confirm
   that boundary explicitly before writing any workaround.

## Mode 2 — Cold Forest-for-Trees Audit (Post-Generation Zoom-Out)

When reviewing an existing codebase, design, or AI-generated tree, ignore test
counts, commit polish, and persuasive README prose, and execute five steps in
order:

1. **Strip the Vocabulary to Raw Physics (2 Sentences):**
   Restate what the system actually has to accomplish on the machine (inputs,
   outputs, durability, concurrency, latency, protocol boundaries) using **zero**
   of the repo's invented nouns or metaphors.
2. **Trace the Causal Removal Chain (Irreducible Physics vs. Self-Inflicted Ratio):**
   Classify every major subsystem into one of three buckets:
   - **Irreducible Domain Physics (PROTECT):** Complexity imposed by reality —
     hardware, OS syscalls, torn-write crash recovery, B-tree splits, wire
     framing, crypto/TLS state machines, lock-free memory ordering, or real
     protocol state transitions. Protect this explicitly, even when dense or
     verbose.
   - **Self-Inflicted Scar Chain (EXPOSED):** Subsystem `B` exists only because
     choice `A` created friction; `C` exists to govern `B`; `D` exists to
     reconcile or hide `C` (`A -> B -> C -> D`). Compute the **Causal Removal
     Yield**: if coordinate `A` changes, which exact downstream files/subsystems
     disappear completely? Watch especially for two stealth patterns:
     - *Self-enforced guardrail walls & LOC Goodharting:* repo-local lint
       scripts that ban importing an owned sibling module (freezing a false wall)
       or enforce arbitrary numeric caps (tight file-length or root-export caps)
       that provoke AI Goodharting — cramming multiple statements onto single
       lines with semicolons or exporting types without their core operational
       verbs. Replace arbitrary numeric cram-caps with structural invariants
       (ban statement-packing, allowlist modules, require complete verb sets).
     - *Central-vtable bundling:* one bloated lifecycle interface or god-struct
       used as glue to force unrelated subsystems into a shared contract (such
       as forcing a fake `pause` state or universal metrics schema onto
       components where it makes no physical sense).
   - **Hybrid (X LOC Physics / Y LOC Self-Inflicted):** When a single file mixes
     a strong irreducible core with cross-cutting lifecycle or adapter scar
     tissue, split the accounting explicitly instead of forcing a misleading
     all-or-nothing label.
3. **Run the 20-Year Human Pain Test:**
   Imagine a sharp systems engineer or mathematician with 20 years, zero boss
   yelling, zero sunk-cost attachment to existing files, and zero tolerance for
   tedious glue. Ask: *At what exact abstraction, file, or boundary would they
   stop and say "No — I refuse to live with this; change the coordinate
   system"?*
4. **Apply the Anti-Dogma Shield:**
   Cross out every candidate criticism driven by cosmetic style, SOLID/OOP
   habits, function length alone, or intolerance for genuinely hard low-level
   code. Keep ONLY findings backed by a concrete self-inflicted causal chain or
   a provably unnecessary layer with zero real load.
5. **Issue a Sharp Coordinate-Shift Verdict (No Vague Advice):**
   Never output generic advice (*"simplify this"*, *"refactor for
   maintainability"*). Every audit ends in one of three crisp outcomes:
   - **Clearance — "This IS it (real physics, leave it alone)":** State what
     irreducible domain complexity justifies the code's size/shape and reject
     any cosmetic/dogmatic rewrite pressure.
   - **Surgical Split — "Keep X (real physics), amputate Y (wrong coordinates)":**
     Use when the core coordinate system is sound and the waste lives in an
     isolatable speculative annex. Explicitly name and defend the load-bearing
     core while targeting only the annex and its direct replacement.
   - **Coordinate Shift — "This is not it, chief":** Use whenever a wrong
     coordinate cuts across multiple modules OR an entire load-bearing subsystem
     was duplicated to dodge a small upstream seam. Name the exact wrong
     coordinate or false wall, trace the `A -> B -> C` causal chain it spawned,
     specify the concrete coordinate shift that dissolves those layers, list
     the exact machinery that vanishes, AND include an explicit **Protected
     Physics** list so strong cores are preserved rather than scrapped. For
     large breaking shifts on an existing codebase, gate destructive execution
     on the owner (and hand off multi-wave surgery to `architectural-convergence`
     once approved).

## Closed Cold Re-Audit Loop (Never Self-Certify "Now It's Good")

An author agent declaring *"we deleted 2,000 lines, tests pass, now it's good"*
after executing a coordinate shift is **meaningless**. Post-surgery euphoria
and anchor bias against the uglier previous version blind the implementing
agent to surviving scar chains, newly introduced glue, or an unresolved core
premise.

- **Never self-certify completion — and never rely on a single combined
  verifier.** Combining bug-finding and coordinate clearance into one
  "convergence verifier" induces confirmation bias (catching localized bugs yet
  rubber-stamping *"This IS it"* while missing surviving scars). The ONLY valid
  stopping proof after a coordinate shift is a **fresh, quarantined dual-critic
  cold re-audit loop**: spawn **two independent, orthogonal hostile cold
  critics** with **zero knowledge of the previous version, the diff, or your
  surgery notes**:
  1. **Hostile First-Principles Theorist:** Form = Function, causal removal %,
     dead fields/variants, Goodharting checks (statement-packing or broken
     half-exports to beat numeric linter caps), and the Anti-Dogma Shield.
  2. **Hostile Production Adversary / SRE:** Memory/FD cap bypasses, hidden
     quadratic or stack-recursion bombs, callback re-entrancy, memory/thread
     shutdown UAF (including allocator-blind sanitizer gaps), and 3-AM
     diagnostic visibility.
- **Loop until BOTH cold critics independently return clearance:** If the
  Theorist clears the coordinate system (`>98%` irreducible physics) while the
  SRE still finds real soundness, stack, or operability defects (or vice versa),
  you are **not done** — fix and loop with fresh quarantined cold critics until
  **both** independently pass.
- **Upgrade the detector on misses:** If a hostile cold critic catches a major
  coordinate error, Goodharting pattern, or failure mode that a prior pass
  missed, capture the missing pattern rather than rationalizing it away.

## Never Fabricate Verification

Never claim to have edited files, compiled code, or run tests/benchmarks that
you did not actually execute.

## Detailed Reference

See [references/playbook.md](references/playbook.md) for the Causal Removal
Worksheet, False-Wall Threshold Table, Anti-Dogma Clearance Checklist, Mid-Flight
Refusal Memo template, and Cold Zoom-Out Audit prompt.
