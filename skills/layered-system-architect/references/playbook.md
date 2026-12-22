# Layered System Architect Playbook

Diagnostic tables, worked layer-extraction patterns, and cold architectural
stratification prompts supporting `SKILL.md`.

## 1. Five-Axis Stratification Matrix (Split vs. Keep Together)

Before creating, splitting, or refusing a layer boundary, test the candidate
seam against all five axes:

| Axis | Question to Ask | Signal of Premature Fusion | Clean Stratified Shape |
| --- | --- | --- | --- |
| **1. Audience & Ontology** | Do two user groups speak incompatible vocabularies or chase different success metrics? | One CLI/UI mixes raw `host:port`, PoW/CPU dials, and raw billing with casual file sharing or chat. | Honest bare-metal engine room for operators; separate zero-address overlay/product where substrate details vanish. |
| **2. Platform vs. User-Space** | Is this a mechanical machine capability or one opinionated protocol/app riding on the machine? | Hardcoded chat/queue/mailbox commands inside a storage/compute driver; name collisions with native node builtins. | Expose minimal generic substrate capabilities (CAS, scoped signed heads, code-pinned shared services); evict protocols up. |
| **3. Domain Generality** | Would a completely unrelated app in the same runtime want this mechanism unchanged? | Process listing (`app ps`), HTTP/WS server, or local HTML app host buried inside one cloud plugin or carrying domain chrome. | Push transport, plain-process registry, and domain-free app host **down** to base libs; keep domain shell chrome **above**. |
| **4. Trust & Custody** | Does one side hold public/self-custodied state while the other holds custodial PII or untrusted UI code? | Adding `--web-accounts` + email/billing SQLite directly into a public content node for "one binary" unity. | Separate isolated machine/OS box (or opaque-origin iframe + capability broker) calling the public substrate strictly as a client. |
| **5. Coordination & Scaling** | Do local host lookups, global consensus, and pure cryptographic addressing have different failure/scaling laws? | Global names requiring matching local handles on every host; `--resolver`/`--type` CLI flag soup; hardcoded port-based node castes. | L0 crypto math + L1 O(1) federated stepping stone + L2 global layer skipping L1 directly to L0; disjoint shell/URL-safe grammar; equal peers with advertised capabilities. |

**Negative Gate (Refuse Over-Splitting):** If **zero** of the five axes divide
two components — for example, a personal blog app legitimately targeting a
compute platform directly, or an N=1 speculative "multi-substrate adapter"
before a second backend exists — **keep them together** and reject the extra
layer.

## 2. Recurring Premature-Fusion Smells & Corrective Moves

| Smell Seen in Day-1 Prototype | Typical Band-Aid (Wrong) | Structural Stratification Move (Right) |
| --- | --- | --- |
| End-users complain about typing `host:port` or seeing resource gauges | Add `--auto-host` and `--quiet-gauges` flags inside the operator CLI | Split the overlay into its own peer-oriented layer with opaque tokens and an invisible substrate pool |
| P2P command collides with native platform feature (e.g., P2P `mail` vs. SMTP `mail`) | Rename to `p2p-mail` inside the platform CLI | Evict all opinionated P2P protocols out of the platform driver into an overlay layer |
| `tool-foo`, `tool-bar`, `tool-baz` PATH sprawl or kernel `--ps`/`--deploy` flags | Add more flags to the C/Go kernel or invent a JSON command registry + resident supervisor daemon | Put ONLY strict directory-lookup resolution (`cmd/resolve` + `-x`) in the kernel; use plain OS process records in a base library |
| Dashboard widget toolkit looks terrible for a rich custom writing/media app | Bolt raw CSS escape hatches and arbitrary HTML overrides onto the dashboard widget toolkit | Share the low-level HTTP/WS transport, keep widgets for dashboards, add a clean domain-free local HTML/JS app host for bespoke apps |
| Single-binary node adds user email/password/billing tables for "unity" | Encrypt the SQLite file in-process and add RBAC middleware | Put custodial accounts on a boring isolated box calling the public node over one port; shelve all-in-one `--web` with a revisit trigger |
| "Primary web nodes" vs. "headless mesh nodes" by port convention | Hardcode port-range preferences in clients | Treat all nodes as equal first-class peers advertising optional capabilities (`web_gateway`, `cas`, `compute`) |
| Team plans a desktop GUI before proving P2P replication/churn survival | Build React/Electron panels wired to mocked status bars | Defer GUI; build Unix CLI + `--json` + pluggable headless multi-peer simulation harness measuring real survival, dedup, and throughput |
| Founder stalls writing a 60-page upfront multi-layer spec before writing code | Write exhaustive wire schemas and plugin registries for 4 unbuilt layers | Ship one concrete, bounded vertical slice with a clean L0 seam and headless tests; extract layers iteratively as real friction surfaces |

## 3. Iterative Layer-Extraction Protocol (Four Steps)

Use this workflow whenever a concrete working prototype reveals a layering
boundary:

1. **Name the friction concretely:** State the exact symptom in plain English
   (leaked addresses, audience clash, trust-model breach, domain chrome in a
   shared lib, kernel bloat, or cross-host squatting).
2. **Run the Five-Axis Split Gate:** Confirm which axis (1–5) justifies the cut
   and verify you are not inventing an N=1 speculative layer.
3. **Design the thin seam before moving code:**
   - **Moving infrastructure DOWN:** strip all domain terms/chrome, define a
     clean domain-free API, and verify the original domain re-attaches cleanly
     on top.
   - **Moving opinionated systems UP:** generalize the substrate's capability
     interface first (preserving security invariants like scoped writes and
     budget caps), move the overlay up, and verify zero downward-to-upward
     code dependencies (`substrate -> overlay` must be `0`).
4. **Record deferred layers with trigger conditions:** Any shelved future shape
   gets a one-sentence trigger (*"Revisit all-in-one `--web` only when the
   account model is boring and someone other than the core node author owns the
   web security surface"*).

## 4. Verbatim Cold Stratification Audit Prompt

Use this prompt with a cold, read-only reviewer when designing a multi-layer
architecture or auditing a prototype that feels increasingly tangled:

```text
You are conducting a cold Architectural Stratification Review of the proposed
design / codebase below.

Evaluate the architecture against five concrete boundary axes:
1. Audience & Ontology (does one surface mix operator/machine dials with
   end-user workflows, or invent fake node castes instead of capabilities?)
2. Platform vs. User-Space (are arbitrary opinionated protocols or apps
   hardcoded inside a substrate/driver instead of consuming generic capabilities?)
3. Domain Generality & Kernel Minimalism (is domain-free infrastructure—like
   HTTP transport, process management, or local app hosting—buried inside one
   domain plugin, or are workflow opinions creeping into a language/runtime kernel?)
4. Trust & Custody Boundaries (does a single binary or plane mix public/
   self-custodied state with custodial third-party PII or untrusted UI code?)
5. Coordination, Addressing & Deferral (do higher layers go through L1 host
   tables instead of skipping to L0 crypto math? Are premature GUIs or upfront
   multi-layer cathedrals being built before a headless vertical slice proves
   system physics?)

STRICT RULES:
- Ground every recommendation in concrete components, paths, flags, or trust
  boundaries from the material provided.
- Apply the Negative Gate: explicitly REFUSE gratuitous layers when a direct
  substrate consumer or single concrete slice is cleaner without extra indirection.
- Output four sections:
  1. Layer Map (honest strata, each with one audience and one trust model)
  2. Extract / Split / Evict (what moves down to base infra, what moves up out
     of the substrate, and what gets isolated into its own box/sandbox)
  3. Defer ("True, Not Now" items with explicit revisit conditions)
  4. Keep Together (direct paths and seams that must NOT be over-split)
- Never fabricate test or benchmark execution.
```
