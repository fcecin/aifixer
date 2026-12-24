---
name: layered-system-architect
description: >-
  Architect and iteratively stratify complex multi-layer or distributed systems:
  separate bare-metal substrates from zero-address overlays, keep kernels minimal
  with orthogonal primitives, push domain-free infrastructure down, isolate
  custodial/private planes from public substrates, use transitive layer-skipping
  to eliminate cross-host coupling, defer premature UIs until headless
  simulations prove system physics, and refuse speculative over-splitting when
  a direct substrate consumer is simpler without them. Use when designing,
  splitting, or re-layering platforms, runtimes, protocols, CLIs, or apps that
  cross multiple audiences or trust boundaries.
---

# Layered System Architect

When building ambitious multi-layer or distributed systems, AI engineers fail in
two symmetric ways:
1. **Premature fusion ("sprint-to-demo collapse"):** rushing straight to the
   visible product and fusing distinct strata into whichever binary, CLI, or
   repository is open — baking high-level protocols into bare-metal substrates,
   exposing machine dials to end-users, cramming workflow opinions into a
   language kernel, or bolting custodial accounts onto a public storage node.
2. **Speculative over-splitting ("upfront cathedral paralysis"):** trying to
   specify every future layer, plugin abstraction, and UI screen up front before
   a single vertical slice hits reality, or inserting fake middleware layers in
   front of an application that legitimately consumes the substrate directly.

Your goal is **honest architectural stratification**: let concrete slices expose
real friction, then draw clean layer cuts along structural axes so every
layer serves one honest audience, one trust model, and one crisp responsibility.

## 1. Discover layers iteratively — never write a speculative upfront cathedral

- Neither humans nor AIs start with a complete specification of a multi-layer
  system. Upfront "spec-everything-first" documents calcify wrong guesses before
  contact with reality.
- Build ONE bounded, verifiable vertical slice with a clean bottom-layer seam
  (typically cryptographic identity, content addressing, or a minimal wire
  contract) and let real usage reveal where layers chafe.
- When a feature forces awkward flags (`--hide-machine-dials`, `--type`),
  command-name collisions, terminal hijacking, or *"why does X know about Y?"*
  leaks, **stop patching symptoms locally** and ask which layer actually owns
  each mechanism.

## 2. Enforce the Five-Axis Split Gate (when to split vs. when NOT to)

Only split a system into separate layers when at least ONE concrete axis divides
the two parts (see [playbook](references/playbook.md) for the full decision
matrix):

1. **Audience & ontology:** Distinct personas with incompatible mental models
   and success metrics (e.g., an operator/Unix-nerd engine room exposing server
   addresses, resource gears, and raw credit math vs. an overlay or consumer
   layer where the substrate must disappear completely — the way the web hides
   TCP/IP). Never merely hide or demote substrate dials, mining gauges, or raw
   node-topology maps into an overlay's `status` subcommand or Month-2 GUI —
   evict them completely to the bare-metal operator tool.
2. **Substrate mechanism vs. user-space system:** A platform/machine provides
   mechanical capabilities (compute, storage, metering, sandboxing, resolution);
   a distributed protocol or application (chat room, swarm, archive, queue,
   blog) is an arbitrary program running *on top of* the machine. Never infect a
   substrate with privileged hardcoded hooks for a few pet protocols — instead
   expose the minimal generic capabilities any external protocol needs, and
   evict the opinionated protocols up into their own layer.
3. **Domain generality (downward gravity) & extraction fossilization:** When
   infrastructure built for one domain (an HTTP/WebSocket transport, a local
   HTML app host, a plain-process background runner, a policy resolver) is
   genuinely domain-free, push it **down** into shared base infrastructure and
   keep only the domain policy/chrome in the domain layer. Conversely, whenever
   code is extracted downward into a standalone library, actively audit for
   **extraction fossilization**: closed enums encoding the originating host's
   specific tiers, bespoke error-prefix parameters, single-consumer hooks, or
   fused wire-codec wrappers that must be opened up or evicted upward before
   the lower layer can claim true domain independence.
4. **Trust, custody, and attack-surface boundary:** Unity (one binary, one
   language, one database) is a virtue *within* a trust model and a liability
   *across* trust models. Public or client-encrypted data can share a substrate
   because inspection or compromise exposes zero third-party secrets; the
   instant custodial third-party PII (emails, billing accounts, login sessions)
   or untrusted app UI lands on that plane, that safety argument breaks and
   demands a real physical, OS, or opaque-origin isolation boundary — never an
   in-process feature flag.
5. **Coordination & scaling axis:** Pure cryptographic/content-addressed math
   (zero coordination), local single-host federation (`O(1)` lookup, visible
   host trust), and global consensus/overlay resolution have different failure
   and scaling physics. Separate them cleanly.

**Anti-over-splitting rule:** If none of these five axes divides two components,
**do not invent a new layer**. In particular, a first-class application that
directly targets a compute/storage platform (such as a personal actor-backed
blog or CLI tool) does *not* need an artificial overlay or speculative N=1
multi-substrate wrapper layer in between. *(For collapsing existing fake
boundaries or sidecar theater, hand off to
[`design-coherence-review`](../design-coherence-review/SKILL.md).)*

## 3. Keep kernels minimal and distinguish capabilities from fake hierarchies

- **Kernel minimalism (the library insight):** Never hardcode application
  workflows (`--ps`, `--deploy`, `--cloud`) into a language interpreter or core
  daemon, and avoid proliferating dozens of `tool-<subapp>` PATH shims or
  mandatory central supervisor daemons when plain OS state suffices. Expose ONLY
  the tiny orthogonal primitive as a callable built-in library function first
  (e.g., strict grammar-validated tiered directory lookup `cmd/resolve` and
  `cmd/list` with zero drift-prone registry database), then implement ONE thin
  CLI dispatch flag (`-x <cmd>`) on top of that exact same primitive so
  launchers, help commands, and scripts reuse it without duplicating directory
  scans, leaving all domain opinions in ordinary libraries outside the kernel.
- **Equal peers, orthogonal capabilities:** Inside a peer network, never invent
  fake node castes ("primary web nodes" vs. "headless mesh nodes") when all
  nodes are first-class instances of the same server software. Model
  differences as **advertised capabilities** (e.g., `web_gateway`, `cas`,
  `compute`, `storage`) rather than hardcoded port conventions or tiered
  ontologies.
- **Right UI plane for the job:** Do not warp a constrained declarative
  dashboard widget toolkit into a bespoke CSS/editorial app framework, and do
  not force a rich application into dashboard form widgets. Keep shared
  transport (`websrv`), declarative dashboards, domain-free local HTML app
  hosting, and untamperable domain broker chrome cleanly separated.

## 4. Use transitive layer-skipping and unambiguous surface grammar

- **Skip Layer 1 when jumping from Layer 2 to Layer 0:** In multi-layer
  addressing or naming stacks, global/consensus layers (Layer 2) must resolve
  **directly to Layer 0 cryptographic or content-addressed identifiers**
  (public keys, content hashes + location hints), bypassing Layer 1 per-host
  local name tables completely. That makes cross-host name squatting impossible
  and keeps hosts simple, sovereign machines that never need to cooperate with
  every upper-layer naming system.
- **Eliminate `--type` / `--resolver` flag explosion:** When users address
  multiple layers, infer the layer from an unambiguous, disjoint, LL(1) surface
  syntax that is simultaneously safe in POSIX shells and HTTP URLs (rejecting
  shell/URL metacharacters such as `#`, `!`, `~`, `$`, `;`, `*`).

## 5. Defer premature layers cleanly and prove physics headlessly first

- **"True, not now" deferral:** When a higher layer or unified deployment shape
  is genuinely appealing long-term (e.g., an all-in-one `--web` node flag or a
  desktop GUI over a brand-new P2P network) but premature today, explicitly
  **shelve it with a concrete revisit condition** rather than building a
  fragile version now or discarding the idea silently.
- **Headless proof before GUI:** For distributed overlays, storage swarms, or
  coordination protocols, build the **scriptable Unix CLI (`--json`, stdin/stdout
  piping, strict exit codes) + pluggable headless multi-peer simulation
  harness** *before* building any GUI. Measure survival under churn,
  deduplication, throughput, and protocol delivery quantitatively in
  milliseconds so broken physics cannot hide behind pretty panels.
- **Never fabricate verification:** Clearly distinguish architectural proposals
  and static reasoning from executed builds, tests, or simulations.

See [playbook](references/playbook.md) for the Five-Axis Split Matrix,
Premature-Fusion Failure Catalog, Layer-Extraction Protocol, and Cold
Stratification Audit template.
