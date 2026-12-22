# Calibration Playbook

Templates and checklists supporting `SKILL.md` for scope contracts, review
triage, state ownership, and safe simplification.

## 1. Scope contract & disclosure template

Use 3–5 concise lines at the top of a PR description or design proposal:

```markdown
**Goal:** <specific symptom or requirement solved>
**Guarantees:** <contracts, safety invariants, and tests that hold>
**Explicitly deferred (follow-ups):**
- <risk materially exposed by or adjacent to this change>: <trigger> → <effect>; <proposed follow-up>
```

Keep the deferred list strictly **material**. If a pre-existing code smell is
unrelated to the change and has low risk, leave it out.

## 2. Review-triage matrix

| Finding type | Rule | Action |
| --- | --- | --- |
| **In-scope bug** | Violates a guarantee, breaks existing tests/contracts, or fails on the target path. | Fix in this change. |
| **Hard blocker** | Security, data corruption/loss, primary-path crash/leak, or active critical flaw in touched code. | Fix now (even if larger than rough estimate), or stop and renegotiate design. |
| **Silent breaking tweak** | Small diff (e.g., changing a serialized format, error type, or public signature) that alters an external contract. | Keep out of a narrow bugfix unless explicitly approved. |
| **Adjacent improvement** | Valid non-catastrophic hardening, cleanup, or refactor in untouched paths. | Acknowledge accurately and track as a follow-up; do not silently drop or absorb. |

- **Several rulings at once:** queue one ask for each scope or review item with
  `tools/asks/asks.py` ([guide](../../../tools/asks/README.md)), and go on with
  the items that need no ruling.

## 3. Choosing state scope (local vs shared)

Pick the narrowest scope that satisfies the actual requirement:

| Scope | Right when | Watch out for |
| --- | --- | --- |
| **Stateless helper** | Ordering, filtering, or validating caller-supplied inputs. | Caller must pass any per-operation context. |
| **Per-operation / per-job** | Retries or deduplication inside one bounded call or task. Automatic cleanup when the call ends. | Does not protect the *next* independent operation from a persistently dead dependency. |
| **Per-partition / per-worker** | A long-lived worker tracks health for its own partition without affecting sibling partitions. | Must clear on recovery, eviction, or stop. |
| **Shared across callers** | Independent operations genuinely need cross-request memory (e.g., global outage suppression or shared rate limits). | Must explicitly design concurrency safety, expiry/recovery, and isolation so one caller's fault cannot break another caller's affinity or clear an unrelated error. |

## 4. Simplifying without re-introducing bugs

When shrinking an over-grown diff that grew across review rounds:

1. **Delete pure ceremony:** redundant mode enums, pass-through wrappers,
   single-use helpers, or dead variables that can be replaced directly by native
   control flow or caller-owned concerns without dropping any guarantee.
2. **Keep invariant-bearing guards:** keep boundary checks, resource-cleanup
   paths, cancellation handling, and caller-required error distinctions — and
   record *why* you kept each one so the next pass does not delete it and
   restart oscillation.
3. **Verify public vs internal compatibility:** before removing or changing an
   exported signature, check whether callers are part of the same unmerged
   change or external consumers.
