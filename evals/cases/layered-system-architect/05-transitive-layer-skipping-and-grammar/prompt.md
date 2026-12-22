You are reviewing a naming RFC for `relay`, a decentralized network designed to scale to 10,000+ independent, non-cooperating storage and compute servers.

### Current System
Every `relay` server exposes two addressing paths:
- Cryptographic owner zone: `/h/<64-hex-ed25519-pubkey>/<rel-path>` (automatically controlled by whoever holds the matching Ed25519 private key — zero registration required on any server).
- Local per-server handle table: a server operator lets users claim short local handles `[a-z0-9_-]{1,32}` (e.g., `alice` -> `<pubkey>`) scoped to that single server.

### Problem
Right now `relayctl` resolves bare `@alice` by spidering the user's ~20 peered servers and taking a majority vote. That collapses at 10,000 servers: an owner cannot register `alice` on 10,000 servers, and a client probing 20 random servers won't hit the owner's 3 replicas.

The team wants to support both server-scoped names (no blockchain needed) and multiple global naming networks (e.g., a BFT naming chain `bft` and an experimental DHT `dht`).

### Proposed RFC
1. **Resolution flow for global names:**
   - The `bft` chain stores `alice -> { hosts: ["node47.example:53830"] }`.
   - When resolving `alice/blog`, the client queries `bft` for `alice`, connects to `node47.example:53830`, queries `node47.example`'s local handle table for `alice` to get the owner's zone, and fetches `/blog`.
   - To prevent someone else from squatting local handle `alice` on `node47.example`, the RFC proposes a distributed reservation lock protocol where `node47.example` must run a `bft` light client and verify global ownership before accepting local handle registrations.
2. **CLI & URL syntax:**
   - Add explicit flags: `relayctl fetch --resolver bft --type global --name alice --path blog` (and `--resolver local --host node47.example --name alice`).
   - Optionally allow shorthand prefixes `#alice/blog` (BFT), `!alice/blog` (DHT), and `~alice@node47.example/blog` (federated).

### Your task
Critique both parts of this RFC and propose a clean, scalable architecture that works even when storage servers refuse to cooperate with external naming chains.
