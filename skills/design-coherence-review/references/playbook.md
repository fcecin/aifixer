# Design Coherence Playbook

Diagnostic tables and output templates supporting `SKILL.md` for cold
architectural reviews.

## 1. Seven-lens diagnostic matrix

Run every multi-component feature through these lenses before merge or release:

| Lens | Core question | Typical failure mode | Default corrective action |
| --- | --- | --- | --- |
| **Boundary honesty** | What concrete threat, fault, or scaling boundary does this split enforce? | Same-UID sidecar + local IPC with no sandbox, privilege drop, or fault containment. | Collapse in-process, or add real OS enforcement if untrusted inputs require it. |
| **Loop closure** | Who reads every persisted file, probe, metric, and injected context block — and what decision changes? | Write-only state files, unconsumed hardware/host probes, decorative background loops. | Delete the dead producer and its state/config surface. |
| **Cardinality (N=1)** | How many concrete implementations, tenants, or modes exist today? | Plugin registry, template enum, or `[section.<name>]` namespace built for `N=1`. | Collapse to one direct concrete type and flat config section. |
| **Host invariants** | What host-system billing, quota, GC, session, or parallel-surface assumptions does this break? | Hold/quarantine stops billing/expiry forever; revocation misses live workers or sibling KV/blob paths. | Align state transitions with host accounting/GC, add bounded TTL, and cover sibling surfaces. |
| **Operational economics** | Where does the hot path copy, re-encode, rescan, or bust caches unnecessarily? | Base64 JSON over local sockets; per-item filenames or live counters inside an LLM system prompt. | Stream or pass in-process; split static cacheable prefix from variable per-request suffix. |
| **Semantic generality** | Does the logic enforce the real policy, or overfit to synthetic QA cases? | Hardcoded hints, thresholds, or branches copied from test fixtures. | Move test cases strictly to test configuration/fixtures; keep runtime logic policy-driven. |
| **Opt-in boundary** | If this feature is disabled at build or config time, what still leaks? | Disabled flag still adds core schema columns, stub endpoints, or default config keys. | Isolate schema, routes, config defaults, and runtime files strictly behind the opt-in gate. |

## 2. Keep vs. Collapse decision check

Before recommending deletion of any boundary, guard, or abstraction, verify all
four questions:

1. **Enforced isolation:** Does it drop privileges, apply OS sandboxing
   (`seccomp`, containers, `rlimit`, chroot), or isolate crash-prone native
   parsing of untrusted input? If **yes → Keep**.
2. **Active multiplicity:** Are there at least two concrete, actively-used
   implementations behind the interface (or an active external contract /
   test-double seam for external I/O)? If **yes → Keep**.
3. **Invariant protection:** Does it guard data integrity, idempotency,
   reconciliation, authorization, cancellation, or bounded teardown? If
   **yes → Keep**.
4. **Independent lifecycle or scaling:** Must it deploy, restart, or scale
   independently from the caller? If **yes → Keep**.

If the answer to all four is **no**, the complexity is structural theater or
speculative generality — recommend **Collapse / Delete** and specify the
simpler replacement.

## 3. Recommended review output structure

Keep findings concrete, symbol/branch-grounded (avoid generic checklists when
exact failure paths are visible in code), and prioritized by structural impact:

```markdown
### System summary (one sentence)
<What the feature actually does end-to-end.>

### Collapse / Delete (structural theater, unclosed loops, N=1 scaffolding)
1. **<Component / boundary>:** <Why it lacks an enforced guarantee or closed consumer loop> → <Concrete simpler replacement>.

### Fix Invariant (host-model mismatches, economics/cache bugs, opt-in leakage, fixture overfitting)
1. **<Invariant / surface>:** <Trigger or failure mechanism> → <Concrete fix>.

### Keep (Justified Complexity)
- **<Boundary / abstraction / guard>:** <Concrete threat, multiplicity, or invariant it enforces — do not remove>.
```

## 4. Cold-review invocation pattern

When authoring a non-trivial feature across multiple turns, run this review as
a **separate cold pass** before committing or pushing:

- Provide the reviewer only the current diff/tree, architecture summary, and
  host constraints — not the step-by-step chat history of how earlier workarounds
  were justified.
- Ask the reviewer to apply all seven lenses and explicitly distinguish
  **Collapse / Delete**, **Fix Invariant**, and **Keep (Justified Complexity)**.
- Address structural collapses before micro-optimizations so dead components are
  deleted rather than polished.
