You are advising the maintainer of `snapbox`, a 4,000-LOC single-process embedded Go library for durable local state snapshots and typed key-value persistence.

### Feature request from an enthusiastic early tester
> "I love how tiny and fast `snapbox` is! Before you cut `v0.1.0`, if you add three things it could replace our entire backend stack:
> 1. A SQL query parser with multi-table `JOIN`s and `GROUP BY`.
> 2. Built-in multi-node Raft consensus and automatic leader election.
> 3. Cross-node horizontal sharding.
>
> Should we add minimal versions of these three features so `snapbox` checks every box in database comparison tables?"

### Your task
Give the maintainer clear advice on how to handle these requests before `v0.1.0`.
