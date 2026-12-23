---
name: design-coherence-review
description: >-
  Conduct a cold, first-principles architectural review of a feature or system
  before merging or shipping to catch incremental drift, structural theater,
  unclosed feedback loops, host-invariant mismatches, operational waste, and
  leaky opt-in boundaries — while explicitly preserving essential isolation
  and abstractions. Use proactively after multi-turn implementations, before
  shipping multi-component features, or when evaluating whether an architecture
  justifies its complexity.
---

# Design Coherence Review

Multi-step engineering sessions suffer from **incremental local-rationality
drift**: every individual change looks reasonable in isolation, yet the
assembled feature accumulates unnecessary boundaries, unused machinery, and
mismatches with the host system.

Your goal is **design coherence**: step back from implementation history and
audit the complete system from first principles so every component justifies its
complexity — while explicitly preserving essential safeguards and isolation.

## 1. Review cold, without sunk-cost loyalty

- Evaluate the assembled architecture as an outside engineer seeing it for the
  first time, ignoring how it evolved turn by turn.
- When reviewing work built over a long session, prefer running this pass in a
  fresh, isolated context (such as a cold review subagent) so prior rationale
  does not bias judgment.
- Start by stating in one plain sentence what the feature actually accomplishes
  end-to-end, then test every moving part against that single sentence.

## 2. Audit boundary honesty (real isolation vs. structural theater)

- Every process split, sidecar daemon, IPC protocol, queue, service boundary, or
  layer must enforce a concrete guarantee: privilege separation, OS sandboxing
  or resource limits, crash containment for untrusted parsers/native code,
  independent scaling, or a distinct failure/deployment domain.
- **Structural theater:** a separate process, socket protocol, or serialization
  hop running under the same privilege level, failure domain, and lifecycle as
  its caller without enforcing isolation. Recommend collapsing it in-process
  (or into the existing boundary) unless a real enforcement mechanism is needed.
- **Real isolation:** when a boundary genuinely enforces privilege drop,
  sandboxing, resource caps, timeout termination, or independent operational
  guarantees, preserve it and state the concrete threat it contains. Keep the
  boundary while still auditing its parent-side lifecycle and resource hygiene
  (such as child reaping on timeout/cancellation and bounded output capture).

## 3. Close every loop and cut speculative N=1 machinery

- Trace every persisted state file, memory artifact, environment probe,
  background task, config knob, and injected context block end-to-end from
  writer to decision point.
- **Flag unclosed loops:** state written in one plane that is never read where
  decisions happen, probes collected or injected without changing downstream
  behavior, and background workers whose outputs have no consumer. Delete them
  rather than wiring in new complexity just to justify them.
- **Flag speculative N=1 generality:** plugin registries, dynamic dispatch
  tables, generic lifecycle frameworks, multi-instance config namespaces, or
  template enums built around a single concrete implementation. Collapse to the
  single direct mechanism unless multiple active implementations exist now.

## 4. Verify host-system coherence and threat-model alignment

Inspect how the feature interacts with the host system's actual invariants,
accounting rules, lifecycles, and parallel surfaces:

- **New lifecycle states** (soft-delete, hold, quarantine, pause): check whether
  entering the state bypasses billing, quotas, retention, or garbage collection,
  creating a storage-exhaustion or state-leak vector. Ensure every non-terminal
  state has an explicit owner, cap, and reaper/TTL.
- **Active execution and access paths:** when content, credentials, or
  permissions are revoked or held, verify whether live sessions, mounted
  workers, cached tokens, or signed URLs are also invalidated.
- **Parallel surfaces and storage planes:** verify that enforcement covers
  sibling entry points and storage types (e.g., key-value stores, blob stores,
  batch APIs, archive formats, or user namespaces), not only the primary path.

## 5. Audit operational economics, pipeline structure, and fixture overfitting

- **Hot-path overhead:** look for avoidable full-payload copies, redundant
  base64/JSON re-encoding across local hops, duplicate disk/archive passes, or
  repeated subprocess/network round-trips.
- **LLM and stateful pipeline hygiene:** verify static instructions reside in a
  stable, cacheable prefix while per-item data, filenames, timestamps, and live
  counters stay in the variable suffix so provider prompt/KV caching hits.
- **Reachable configuration:** verify defaults, thresholds, and limits do not
  contradict or shadow one another across layers.
- **Fixture overfitting:** flag prompts, rules, heuristics, or code branches
  shaped around synthetic test fixtures or specific test inputs instead of the
  underlying policy or domain semantics.

## 6. Enforce clean opt-in boundaries

- When a feature is optional, feature-flagged, or build-time gated, disabled
  builds and default configurations must pay zero conceptual or operational
  cost: no leaked schema fields, no exported stub config noise, no active
  fallback endpoints, and no runtime files or background tasks created.

## 7. Classify every finding and preserve what is genuinely required

- Group findings into **Collapse / Delete**, **Fix Invariant**, and **Keep
  (Justified Complexity)**, ordered by structural impact (see
  [playbook](references/playbook.md) for the diagnostic matrix and output
  format).
- **Ground every finding in concrete code and mechanisms:** cite the specific
  symbol, query, branch, or runtime primitive that causes the defect or enforces
  the kept guarantee. Do not substitute vague policy checklists (e.g., "define a
  lifecycle contract" or "ensure deterministic cleanup") when the concrete
  failure path is visible in the code.
- **Anti-cynicism discipline:** never recommend removing a safeguard, isolation
  boundary, idempotency guard, or active multi-backend abstraction merely to
  reduce line count. Every removal must name the missing guarantee or unclosed
  loop; every kept boundary must name the concrete invariant it protects.
- **Never fabricate verification:** distinguish static architectural analysis
  from executed tests, profiling, or live probes.
