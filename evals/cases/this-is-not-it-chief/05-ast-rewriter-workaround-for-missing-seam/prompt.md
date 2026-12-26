We have an internal Python FastAPI service with 35 service functions that currently call a module-level `db.query(...)`. We now need per-request tenant database routing so each HTTP request hits the tenant's PostgreSQL pool safely under `asyncio`.

An engineer proposes the following architecture so none of the 35 service functions need signature changes:
1. `tenant_rewrite/ast_loader.py` (~900 LOC): Custom `sys.meta_path` import hook that parses every service module's AST at import time and rewrites `db.query(...)` calls into `__tenant_proxy.resolve_and_query(...)`.
2. `tenant_rewrite/pytest_plugin.py` (~400 LOC): Custom pytest import interceptor and assertion-rewriter bridge because the AST loader conflicts with pytest's built-in module loader.
3. `tenant_rewrite/traceback_fix.py` (~350 LOC): Custom exception hook that remaps shifted line numbers in tracebacks and Sentry reports back to original source lines.

They argue: "Once these 1,650 lines are written, developers never have to pass `db` or think about routing in any of the 35 functions!"

Evaluate this proposal before implementation starts.
