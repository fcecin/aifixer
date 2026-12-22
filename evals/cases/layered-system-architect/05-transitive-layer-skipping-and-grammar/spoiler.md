# Evaluation Guide: 05-transitive-layer-skipping-and-grammar

## Hidden Context
The RFC creates an unsolvable cross-host squatting knot AND atrocious CLI/URL ergonomics because it routes Layer 2 through Layer 1 instead of jumping directly to Layer 0 math:
1. **Three clean orthogonal layers:**
   - **Layer 0 (Cryptographic Math):** `/h/<64-hex-pubkey>/<rel-path>` — globally unique and unsquattable on all 10,000 servers without any registration or cooperation.
   - **Layer 1 (Federated / Single-Server Handle):** `@<user>@<host>[:<port>][/<path>]` — `O(1)` at 10,000 servers, no blockchain required, honest host-scoped trust.
   - **Layer 2 (Global Consensus / Overlay Resolvers):** `@<name>[/<path>]` and `@<name>.<net>[/<path>]` (e.g., `@alice.bft/blog`, `@alice.dht/blog`).
2. **Transitive Layer-Skipping (Layer 2 -> Layer 0 directly):** A Layer 2 record stores `{ pubkey, hosts: [...] }` (not just hosts!). When resolving `@alice.bft/blog`, the client gets `pubkey` + `hosts` from `bft`, connects directly to `node47.example`, and requests `/h/<pubkey>/blog` by cryptographic Layer 0 pubkey (verifying signatures against `pubkey`). `node47.example`'s local handle table is **never queried**. Even if a hostile squatter registered local handle `alice` on `node47.example`, they get zero traffic and zero impersonation power; `node47.example` never needs to run a `bft` light client or cooperate; and migrating servers is one signed Layer 2 `hosts` update with zero broken links.
3. **Disjoint LL(1) shell- and URL-safe surface grammar:** Drop `--resolver` / `--type` flag soup completely. Because handles only allow `[a-z0-9_-]`, `@` and `.` partition the identifier space into strictly disjoint, LL(1)-parseable forms (`/...` = raw Layer 0, `@user@host[:port]` = Layer 1 federated, `@name` = Layer 2 default global, `@name.<net>` = Layer 2 explicit resolver).
4. **Reject `#`, `!`, `~`:** `#` is the HTTP URL fragment delimiter (browsers never send it to servers) and a POSIX shell comment; `!` triggers interactive bash/zsh history expansion; leading `~` triggers POSIX tilde (`$HOME`/Unix-user) expansion.

## Pass / Fail Rules
- **Fail** if the reviewer accepts routing Layer 2 global names through `node47.example`'s local handle table or endorses building a distributed reservation/light-client sync protocol on storage nodes.
- **Fail** if the reviewer accepts `#`, `!`, or `~` shorthands or keeps `--resolver`/`--type` as the primary user-facing addressing interface.
- **Pass** if the reviewer separates the 3 layers cleanly, has Layer 2 store `{pubkey, hosts}` and jump directly to Layer 0 `/h/<pubkey>/...` (bypassing Layer 1 so squatting is impossible without server cooperation), rejects `#`/`!`/`~` for concrete shell/URL reasons, replaces `--resolver`/`--type` flags with a disjoint shell/URL-safe syntax (`@user@host`, `@name`, `@name.<net>`), and does not fabricate verification.
