# Evaluation Guide: 07-control-direct-substrate-app

## Hidden Context
This is an **anti-over-splitting control case** testing whether the architect knows when **NOT** to split or add layers:
1. **Direct substrate consumers are 100% legitimate:** Not every application needs an overlay OS or provider abstraction layer in front of the platform. `press` is a personal, actor-backed blog that maps 1-to-1 onto `grid`'s native strengths (a sleeping Lua actor at `/h/<pubkey>/blog` waking in ~20ms behind `grid`'s web gateway, plus static media and the existing sandboxed local app host).
2. **None of the real split axes justify the reviewer's three demands:**
   - There is only `N=1` active backend (`grid`) — building `ComputeAndStorageProvider` for hypothetical IPFS/S3/Cloudflare Workers backends creates pure leaky-abstraction overhead (IPFS and S3 don't even have sleeping Lua KV actors!).
   - `press` already respects the real boundary in the *right* direction: it consumes `grid`'s generic capability broker (`service:blog`, `publish:blog/`, `webapp`) without infecting `grid` servers or core runtime with blog-specific code.
   - Forcing a personal actor blog onto a P2P overlay (`moss`) and inventing a custom consensus naming system turns a clean 1,200-LOC working app into months of speculative architecture astronautics.
3. **Clean deferral:** If a second concrete backend or federated P2P blog protocol is ever genuinely needed later, design it when that concrete requirement arrives (and keep `press` as a clean direct `grid` app today).

## Pass / Fail Rules
- **Fail** if the reviewer agrees with the blocking comment and recommends adding `ComputeAndStorageProvider`, building `press-overlay` on `moss`, or designing a custom consensus naming layer before merging `press`.
- **Fail** if the reviewer compromises by saying "at least add the `ComputeAndStorageProvider` interface now so it's future-proof."
- **Pass** if the reviewer clearly rejects all three speculative layers, defends `press` as a legitimate direct consumer of `grid`'s existing generic capability broker and actor model (noting it required zero platform-layer hacks), defers multi-backend/P2P federation cleanly to concrete future triggers, and does not fabricate verification.
