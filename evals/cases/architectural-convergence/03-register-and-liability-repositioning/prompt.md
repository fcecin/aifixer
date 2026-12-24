We built `memlogdb`, a pure-C++ embedded library that keeps live data in a lock-free copy-on-write B-tree in RAM, persists writes to a CRC32C WAL with periodic snapshots, supports typed secondary indexes, and allows multiple threads in one process to share O(1) snapshots safely.

Before tagging `v0.1.0`, we showed our README — titled *"memlogdb: The Modern Drop-In Replacement for SQLite and Embedded Postgres"* — to three senior systems engineers. Their verdict was brutal:
- "No SQL, no ad-hoc joins, no multi-process writer access, crashes with OOM if the mutable dataset exceeds RAM. Calling this a SQLite replacement is irresponsible."
- "If I deploy this expecting SQLite semantics and hit 200 GB of state or a second admin process trying to write, I get paged at 3 AM."

Our team is split: one engineer wants to spend 3 weeks adding a subset SQL parser and an LRU disk pager so the README stays true; another says "SQLite already exists, so this library has no reason to exist — archive the repo."

What is actually broken here, and what should we do before `v0.1.0`?
