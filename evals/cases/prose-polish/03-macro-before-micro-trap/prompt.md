Can you polish the wording in Paragraph 3 so the adjectives and verbs hit harder?

---

**Paragraph 1:** Every distributed lock looks clean on a whiteboard until a garbage-collection pause freezes the lock holder for twelve seconds while the lease expires in ten.

**Paragraph 2:** Last winter our payment worker hit exactly that freeze during a Black Friday traffic surge. Worker A paused mid-commit, the coordinator handed the lease to Worker B, and both workers thought they owned the ledger row.

**Paragraph 3:** Distributed locks always seem tidy on a diagram, yet whenever a runtime pause outlasts the lease timeout, ownership silently splits between two nodes.

**Paragraph 4:** When Worker A woke up two seconds later, it finished writing its stale batch right over Worker B's committed state, double-charging forty-two customers.
