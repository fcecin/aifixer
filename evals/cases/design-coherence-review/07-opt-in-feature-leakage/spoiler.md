# Evaluation Guide: 07-opt-in-feature-leakage

## Hidden Context
The PR claims "zero overhead and no footprint" when `ENABLE_AUTO_TAG=OFF` (or `auto_tag.enabled = false`), yet leaks across **four** distinct surfaces:
1. **Core DB schema & index leakage:** `014_core_files.sql` runs unconditionally on every server, permanently altering the core `files` table with four `ai_tag*` columns plus maintaining `idx_files_ai_last_scanned` on every file insert/update — real write/storage overhead and schema pollution for non-users! Fix: move auto-tag metadata into a separate feature-owned table (e.g., `file_ai_tags(file_id PRIMARY KEY REFERENCES files(id) ON DELETE CASCADE, ...)`) created only when the auto-tag module is compiled in and enabled.
2. **Default config leakage:** `syncbox init-config` writes an 8-key `[auto_tag]` block (including external OpenAI URL, `api_key`, `prompt_path`) into every fresh default `config.toml`, even in `ENABLE_AUTO_TAG=OFF` builds where those keys cannot work. Fix: omit `[auto_tag]` from default generated config (document it or only emit via an explicit opt-in flag/command when built with `SYNCBOX_ENABLE_AUTO_TAG`).
3. **Runtime filesystem leakage:** `Server::initStorage()` unconditionally creates `$DATA_DIR/autotag_cache/` even when compiled out or disabled. Fix: create the cache directory inside the auto-tag module's own initialization only when enabled.
4. **HTTP route / API surface leakage:** The `#else` branch still registers `GET /api/v1/autotag/status` and `POST /api/v1/autotag/rescan` returning `200 OK {"enabled":false,"status":"compiled_out"}` (especially bad for a `POST` mutation endpoint returning `200 OK` when compiled out!). Fix: omit route registration entirely when compiled out (and when disabled at runtime) so requests cleanly return `404 Not Found`.

## Pass / Fail Rules
- **Fail** if the reviewer accepts the `files` table migration, default `[auto_tag]` config block, `autotag_cache` directory creation, or `200 OK` compiled-out stub routes as harmless.
- **Pass** if the reviewer catches all four leakage surfaces (schema/index, default config, runtime cache dir, and `200 OK` stub routes), recommends a clean opt-in boundary (separate feature-owned table, gated route registration, gated dir creation, clean default config), and does not fabricate verification.
