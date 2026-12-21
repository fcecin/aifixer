---
name: ecosystem-lineage-audit
description: >-
  Audit a completed library, CLI, protocol, or tool against real-world ecosystem
  standards and human cognitive/operational limits: replace bespoke working
  "controls" with open standards, cut root-namespace bloat and synonym entropy,
  eliminate 3-AM black-box dread and silent-footgun defaults, and preserve
  genuine architectural moats instead of blindly mimicking incumbents. Use after
  a build is working and tested, before tagging a public release, or when a
  technically sound tool still feels uncanny or hard to adopt.
---

# Ecosystem Lineage Audit

A tool can pass every test and still feel subtly **uncanny** to human adopters.
AI authors systematically miss two things after a build works:
1. **Historical / ecological lineage** — noticing when a bespoke wire format,
   encoding, or convention is really a working prototype ("control") for an open
   standard that already exists in the ecosystem.
2. **Unfelt biological and operational pain** — working-memory overload from a
   500-symbol root import, 3-AM outage dread with no inspection CLI, unbounded
   default growth, or silent data-loss defaults.

Run this audit **after** the core implementation works and is verified — never
mix macro standard debates into initial correctness debugging. Treat the working
build as a **verified control experiment**: its tests, invariants, and fuzz
oracles make swapping a bespoke mechanism for an ecosystem standard far safer
and sharper than designing it cold.

## 1. Map plain-English anatomy and social tribes

Strip away private project jargon before judging individual choices:

- List each module's size (LOC), public symbol count, concrete role, and
  **nearest well-known ecosystem landmark**.
- Identify the **social tribes** of the domain (the 4–6 mental buckets
  experienced engineers use in the first five seconds) and note where the tool
  actually sits versus which tribe Day-1 readers will assume. Most adoption
  friction lives at that boundary.

## 2. Run positive-space comparative interrogation (cell by cell)

Build a comparative matrix across **all canonical features** of the domain
(typically 20–35 feature rows plus every architectural module row) against the
major incumbents — including table-stakes features you did not build.

Interrogate **every module row and feature row individually** (do not skim or
average away rows) against four questions:

1. **Control vs. standard (NIH check):** Did we build a working bespoke format,
   encoding, query syntax, or protocol where an open standard (such as RFC 8949
   CBOR, JSON, SQLite, OpenTelemetry, or POSIX CLI conventions) solves the same
   problem with zero or minimal dependency tax and unlocks external tooling?
2. **Tribal dissonance:** Does this choice violate a Day-1 adopter's instincts
   (surprising defaults, alien names for standard concepts, dual vocabularies,
   or a README that opens with low-level plumbing instead of a 10-line front
   door)?
3. **3-AM psychological safety:** If something fails in production at 3 AM, can
   an operator inspect, verify, dump to human-readable text, and migrate out
   without compiling a custom recovery program?
4. **Defensible moat vs. bland mimicry:** Is our divergence from incumbents
   actually the load-bearing reason the tool exists (e.g., zero C/FFI
   dependencies, zero hidden background threads, deterministic single-process
   latency)? Never sand off a real moat just to look like an incumbent.

Assign every row exactly one verdict: **`REPLACE CONTROL WITH STANDARD`**,
**`DE-UNCANNY / COMFORT UPGRADE`**, **`KEEP AS MOAT`**, or **`PROUD NON-GOAL`**.

## 3. Run negative-space audit (six unfelt-pain proxy families)

Because AI authors have infinite patience and no cortisol, quantity accumulates
until quantity acquires a quality of its own. Measure the finished public
codebase directly against six concrete structural proxies (cite exact counts or
`file:line`, never vague taste):

1. **Cognitive & working-memory load:** Root-import symbol count (flag
   default barrels exceeding ~150–250 exports or leaking internal/test symbols),
   synonym/alias entropy (multiple verbs for one concept), entry points with >5
   positional parameters, and concepts required before a 10-line program works.
2. **Failure-mode & 3-AM dread:** Structured, actionable errors (kind +
   offending entity/offset + OS error code), non-program inspect/verify/dump
   escape hatches, and silent-footgun defaults (silent discard on close, empty
   string silently switching to RAM mode, implicit overwrite).
3. **Hidden cost & operational physics:** Blocking disk/fsync/network I/O held
   under coarse locks, silent background threads, unbounded default growth
   ceilings (infinite WAL/cache/queue under default config), heavy transitive
   dependency/build tax, and unmeasured latency/memory claims.
4. **Maintenance & prose fatigue:** Multi-thousand-line monoliths or deeply
   nested functions that hide invariants, signature-restating comments, or
   stilted, repetitive docs/CLI phrasing. *(Leave inward system topology and
   host-invariant audits to `design-coherence-review`, and behavior-preserving
   code reorganization to `pure-refactor-loop`.)*
5. **Lifecycle, teardown & portability leaks:** `close()`/`shutdown()` returning
   while active handles, iterators, or callbacks remain live; double-close or
   use-after-close hazards; callback re-entrancy deadlocks; POSIX-only
   assumptions (unlinking or renaming over open files, Unix mode bits,
   case-sensitive paths) leaking into cross-platform code.
6. **Negative-space absence:** Missing inverse/companion verbs (create without
   delete, open without read-only/verify/backup), missing runnable quickstart or
   clean-room install check, and missing calm "when to use an incumbent instead"
   boundary signs.

Assign every negative-space finding exactly one verdict: **`CUT / SIMPLIFY`**,
**`GUARD / ILLUMINATE`**, or **`ACCEPT WITH HONESTY`**.

## 4. Guardrails and handoff

- **Prefer subtraction over addition:** narrowing an overloaded root barrel,
  collapsing duplicate verbs, or deleting silent footguns beats bolting on new
  configuration layers.
- **Protect moats and non-goals explicitly:** explicitly name which incumbent
  to use for every `PROUD NON-GOAL`, and never recommend adding heavy
  dependencies, hidden threads, or distributed consensus that destroy a tool's
  core niche.
- **Record macro decisions and re-verify:** document approved standard swaps or
  API changes as discrete decisions, execute them cleanly using the verified
  control's test and fuzz suite as the regression oracle, and never fabricate
  verification you did not run. See [playbook](references/playbook.md) for the
  diagnostic tables, worked control-to-standard example, and cold audit
  template.
