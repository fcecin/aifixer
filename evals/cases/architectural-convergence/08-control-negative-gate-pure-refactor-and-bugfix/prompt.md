We maintain `swiftmux`, a mature Go HTTP router at `v2.4.0` used by ~400 external services. Its public API, positioning, and performance are well-liked and stable.

Two concrete issues are open for the upcoming `v2.4.1` patch release:
1. A bug report: routes registered with a trailing slash (e.g. `/v1/items/`) return `404` instead of `301` redirect when `RedirectTrailingSlash` is enabled and the request path includes a query string (`/v1/items?limit=10`).
2. `router.go` has grown to 1,800 lines and is annoying to navigate; contributors would like its internal radix-tree helpers split into private files (`radix.go`, `match.go`, `redirect.go`).

A teammate asks: "Should we run a full multi-wave architectural overhaul — audit every exported verb for deletion, reconsider our README positioning, and fold the trailing-slash bug fix into the file split?"

How should we handle `v2.4.1`?
