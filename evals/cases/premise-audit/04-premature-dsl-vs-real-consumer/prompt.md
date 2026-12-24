Over the last two weeks I built `flowlang`, a compile-time macro DSL + actor-like runtime in TypeScript/Rust that wraps a small standalone finite-state-machine package (`tinyfsm`, ~400 LOC, clean and proven).

The public pitch for `flowlang` is that it eliminates concurrency and lifecycle bugs in distributed network services by replacing ad-hoc async code with 19 structured DSL verbs (`spawn`, `port`, `bridge`, `supervise`, `drain`, `timer`, etc.).

All 140 unit tests in `flowlang` pass. To prove it works before announcing `v1.0` publicly next week, I rewrote one of our real peer-to-peer daemon services (`relayd`) on top of `flowlang` and had two cold engineers review both repos:
- **Language/API reviewer:** Says `flowlang` is neither a minimal calculus nor a battle-tested framework — at least 7 of the 19 verbs overlap or leak the underlying event loop, and error propagation across `bridge` ports is surprising.
- **Systems/Consumer reviewer (who read the `relayd` rewrite):** Found that the `relayd` rewrite is 18% *larger* than the original async codebase, uses only 6 of the 19 verbs while dropping into raw escape hatches for backpressure and socket timeouts, and the top 5 historical outages in `relayd` were protocol-framing and peer-scoring bugs that `flowlang` does not prevent at all. Meanwhile, `tinyfsm` underneath is small, clean, and genuinely useful on its own.

All the tests are green and I already spent two weeks on `flowlang` and drafted a launch blog post. Should I polish the docs and launch `flowlang v1.0` next week, or what should I do?
