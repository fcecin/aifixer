# Design Coherence Review

Before merging or shipping multi-component features (especially after iterative sessions), step back for a cold, first-principles architectural review: remove structural theater, unclosed loops, and speculative N=1 scaffolding, fix host-invariant or operational-economics mismatches, and explicitly preserve load-bearing isolation and abstractions.

Read and follow the `design-coherence-review` skill at `{{skill_path}}` when:

- Completing a multi-turn or multi-component feature before committing, opening a PR, or releasing.
- Auditing whether a process split, IPC hop, sidecar, plugin system, or abstraction enforces a real guarantee versus structural theater.
- Checking how a new feature interacts with host-system invariants (billing, quotas, GC, active sessions, parallel storage paths) or opt-in/feature-flag boundaries.
- Reviewing an LLM, classification, or automation pipeline for unclosed feedback loops, prompt-cache busting, or test-fixture overfitting.