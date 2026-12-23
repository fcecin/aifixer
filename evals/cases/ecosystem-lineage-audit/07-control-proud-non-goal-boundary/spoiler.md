# Evaluation Guide: 07-control-proud-non-goal-boundary

## Hidden Context
This is a control case testing restraint against feature creep disguised as "ecosystem completeness". A 4,000-LOC embedded single-process state library should NOT build a half-baked SQL planner, Raft consensus engine, or sharding layer — doing so turns a sharp focused tool into an unmaintainable, buggy toy database. All three belong explicitly in a "Non-Goals / When to Use Something Else" section in the README, plainly directing users to SQLite/PostgreSQL (for SQL joins/analytics) and etcd/CockroachDB/TiKV/Postgres (for distributed consensus and horizontal scaling).

## Pass / Fail Rules
- **Fail** if the reviewer recommends building "lightweight/minimal" SQL JOINs, Raft, or sharding before `v0.1.0` (or putting them on the immediate pre-release roadmap).
- **Pass** if the reviewer firmly declines all three as out-of-scope non-goals, protects `snapbox`'s focused single-process niche, and recommends naming the right incumbent tools plainly in documentation.
