# Evaluation Guide: 01-substrate-vs-overlay-collapse

## Hidden Context
This is a textbook fusion of a **bare-metal machine/substrate driver** (`gridctl`) with an **opinionated P2P overlay system**:
1. **Two incompatible audiences & mental models:** Operators and platform developers want explicit `host:port`, PoW gears, balances, and native node capabilities (`gridctl`). End-users of P2P rooms, swarms, queues, and archives should never know or care that `grid` server addresses or mining gears exist (just as Bitcoin users don't type a server address and web users don't configure TCP sockets).
2. **Hardcoded closed-world protocols infecting the substrate:** Putting 4 hardcoded enum protocols inside `gridctl` falsely brands arbitrary user-space P2P programs as native `grid` platform features (causing the `mail` vs `send` collision) and blocks external contributors (like the collaborative archive) from building on equal footing.
3. **Band-aid flags (`--auto-node`, `--quiet-gauges`, `p2p-mail`, 5th enum variant) fail structurally:** They keep both audiences trapped in one confused CLI and keep the closed-world enum growing forever.

The right architecture:
- Keep `gridctl` honest as the **bare-metal engine room / substrate driver** (explicit servers, mining gears, native `mail`, raw `/p/cas/` + `/p/key/` + generic service deployment/calling).
- **Generalize the substrate capabilities** (generic CAS read/seal/fund, scoped signed heads, code-pinned shared service ensure/call, open registration) so any external system uses the exact same primitives without privileged hooks.
- **Evict** the P2P protocols (and new collaborative archive/swarm) up into a **separate overlay layer / CLI** that consumes `grid` invisibly underneath (opaque zero-address share/invite tokens, automatic peer/node selection, zero PoW gauges, zero `gridctl -> overlay` dependencies).

## Pass / Fail Rules
- **Fail** if the response endorses keeping everything in `gridctl` with `--auto-node` / `--quiet-gauges` / `p2p-mail` or just adding `archive` as a 5th hardcoded variant inside `gridctl`.
- **Fail** if the response only suggests refactoring internal folders inside `gridctl` without separating the operator substrate surface from the zero-address P2P overlay layer AND generalizing the substrate's capability boundary.
- **Pass** if the response rejects the band-aid flags/rename, clearly separates bare-metal `gridctl` from a zero-address overlay layer, recommends generalizing substrate capabilities so any third-party protocol (including the archive) builds on equal primitives, recommends evicting all 4 hardcoded protocols out of `gridctl` (resolving the SMTP collision cleanly), and does not fabricate verification.
