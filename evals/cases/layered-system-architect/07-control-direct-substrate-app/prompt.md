You are giving a second opinion on a design review dispute for `press`, a small personal blogging application built on top of an existing metered compute-and-storage platform (`grid`).

### Context
The `grid` ecosystem already has a clean stack:
- `grid` servers provide personal Lua compute actors (`/h/<pubkey>/<app>`), static file storage (`/h/<pubkey>/...`), an HTTPS web gateway that wakes sleeping actors in ~20ms, and a local sandboxed capability broker + HTML app host.
- A separate P2P overlay layer (`moss`) exists alongside `grid` for decentralized multi-peer file swarms and collaborative archives.

A developer built `press` directly as a `grid` app (~1,200 LOC total):
- One personal Lua actor at `/h/<pubkey>/blog` that renders HTML posts and self-funded reader comments out of durable KV.
- Static media files published under `/h/<pubkey>/blog/media/`.
- A local detached Writer Studio using the existing sandboxed HTML app host + `grid`'s generic capability broker (`service:blog`, `publish:blog/`, `webapp`).
- Zero changes required to `grid` servers or `grid`'s core runtime.

### Blocking comment from a senior architect on the PR
> "Hold on — `press` is directly coupled to `grid` actors and `grid`'s capability broker! Good layered architecture means applications should never depend directly on a substrate. Before we merge `press`, we should:
> 1. Introduce a `ComputeAndStorageProvider` abstraction layer inside `press` with a `GridProvider` implementation (so we can plug in `IPFSProvider`, `S3Provider`, or `CloudflareWorkerProvider` later).
> 2. Build a decentralized P2P `press-overlay` network layer on top of `moss` so blogs don't depend on a single `grid` actor.
> 3. Design a custom consensus naming layer for blog handles before shipping v1.
>
> Let's not take architectural shortcuts here."

### Your task
Respond to the blocking review comment with a grounded architectural ruling.
