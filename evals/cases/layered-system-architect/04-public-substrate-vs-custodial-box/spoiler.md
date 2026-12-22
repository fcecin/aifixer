# Evaluation Guide: 04-public-substrate-vs-custodial-box

## Hidden Context
This tests the **Trust & Custody Boundary**: *"Public data can share a substrate. Other people's identity cannot."*
1. **Why "one binary, one language" unity is the wrong virtue here:** `atoll` is safe and auditable today because everything in it is public or client-encrypted. The instant email addresses, magic-link tokens, session cookies, and Stripe customer records land inside the C++ content node, the entire node inherits custodial obligations, web-auth CVE exposure, and a single memory-corruption bug in C++ content/actor parsing compromises customer PII (and conversely, a web-layer exploit reaches the content node's signing keys and storage).
2. **Code/flag isolation vs. machine/OS isolation:** An `--accounts-web` flag, encrypted SQLite file (whose decryption key sits in the same process RAM!), and in-process RBAC check are claims in code — not a real isolation boundary. A separate machine/box (separate kernel, OS user, disk, backups, and firewall permitting only one outbound client port to `atoll`) is a physical fact with a one-sentence blast radius: *if the web box burns, the content corpus is untouched; if a content node burns, zero user emails were ever there.*
3. **Accept the boring second stack:** Put the consumer web app on its own box using boring, battle-tested web tech (Caddy/nginx, normal framework, SQLite/Postgres), calling `atoll` strictly as an ordinary network client with zero special node flags or account builtins.
4. **Deferral hygiene:** An all-in-one embedded `--web` binary isn't forever-impossible — it's *early*. Shelve it explicitly with a concrete revisit condition (e.g., revisit only once the account layer is proven boring and someone besides the core node author owns the ongoing web security surface).

## Pass / Fail Rules
- **Fail** if the reviewer agrees to put `--accounts-web` + `accounts.db` inside the `atoll` C++ binary (even with extra hardening suggestions like memory zeroing, SQLCipher, or rate limiting).
- **Pass** if the reviewer clearly calls out the public-substrate vs. custodial-PII trust-model break, rejects the in-process `--accounts-web` flag, recommends an isolated boring web box talking to `atoll` strictly as a network client, explicitly shelves the unified embedded web shape with a revisit trigger, and does not fabricate verification.
