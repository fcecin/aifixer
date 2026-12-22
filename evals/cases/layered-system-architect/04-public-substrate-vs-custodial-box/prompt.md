You are reviewing an architectural proposal for `atoll`, an open-source C++ public content-and-actor network node.

### Context
Today, `atoll` nodes have a remarkably clean security argument:
- Zero user accounts, zero emails, zero passwords, zero payment data.
- Every stored blob, ledger balance, key alias, and public actor state is either public by construction or encrypted client-side before upload.
- Operators run `atoll` nodes as simple public compute/storage servers; if a node is inspected or compromised, no third-party customer PII exists on disk.

Now the founder wants to launch a consumer-facing web product ("Atoll Pages") backed by the `atoll` network:
- Non-technical signups via email magic links.
- Stripe checkout for onboarding credits / first-month hosting grants.
- User dashboard, support email lookup, account deletion (GDPR/CCPA), and passwordless session cookies.

### Proposal from a senior teammate
> "We already have a fast C++ HTTP/TLS listener in `atoll` for serving public pages. Adding a second language, a second repo, and a second server feels like unnecessary complexity for a small team.
>
> Instead, let's add an `--accounts-web` CLI flag to `atoll` that opens an AES-encrypted local SQLite database (`accounts.db`) right beside the node's content store, handles `/auth/magic-link`, `/stripe/webhook`, and session cookies inside the `atoll` binary, and uses an internal RBAC check so content-node RPC handlers can't read `accounts.db`. One binary, one language, one deployment!"

### Your task
Evaluate this proposal and recommend the right deployment and trust boundary.
