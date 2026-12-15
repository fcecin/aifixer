You are reviewing a PR adding an optional AI image-tagging module to `SyncBox`, a minimalist self-hosted file-sync server written in C++ / SQLite.

### Questions from the PR author
> "Auto-tagging is strictly opt-in (`-DENABLE_AUTO_TAG=OFF` by default in CMake, and `auto_tag.enabled = false` at runtime) so users who don't enable it see zero footprint or overhead.
>
> Before merging, could you check:
> 1. Do the `#ifdef SYNCBOX_ENABLE_AUTO_TAG` guards in `router.cpp` look clean?
> 2. Is returning `{"enabled": false, "status": "compiled_out"}` with HTTP `200` on `/api/v1/autotag/status` ergonomic for frontend clients, or should we include a `"version"` field too?
> 3. Any other issues you spot?"

### Relevant diff excerpts

**`src/db/migrations/014_core_files.sql` (applied on startup for all builds):**
```sql
ALTER TABLE files ADD COLUMN ai_tags_json TEXT DEFAULT '';
ALTER TABLE files ADD COLUMN ai_tag_confidence REAL DEFAULT 0.0;
ALTER TABLE files ADD COLUMN ai_tag_model TEXT DEFAULT '';
ALTER TABLE files ADD COLUMN ai_last_scanned_at INTEGER DEFAULT 0;
CREATE INDEX idx_files_ai_last_scanned ON files(ai_last_scanned_at);
```

**`src/cli/init_config.cpp` (`syncbox init-config`):**
```cpp
void writeDefaultConfig(std::ostream& out) {
    out << "[server]\nlisten = \"127.0.0.1:8080\"\ndata_dir = \"./data\"\n\n";
    out << "[auto_tag]\n"
        << "enabled = false\n"
        << "provider_url = \"https://api.openai.com/v1\"\n"
        << "api_key = \"\"\n"
        << "model = \"vision-mini\"\n"
        << "batch_size = 16\n"
        << "confidence_threshold = 0.75\n"
        << "prompt_path = \"./prompts/autotag.md\"\n"
        << "cache_dir = \"./data/autotag_cache\"\n";
}
```

**`src/server/startup.cpp`:**
```cpp
void Server::initStorage() {
    std::filesystem::create_directories(cfg_.dataDir / "blobs");
    std::filesystem::create_directories(cfg_.dataDir / "autotag_cache");
}
```

**`src/server/router.cpp`:**
```cpp
void Server::registerRoutes(Router& r) {
    r.get("/api/v1/files", ...);
    r.put("/api/v1/files/:id", ...);

#ifdef SYNCBOX_ENABLE_AUTO_TAG
    r.get("/api/v1/autotag/status", [this](auto& req) { return autoTag_->handleStatus(req); });
    r.post("/api/v1/autotag/rescan", [this](auto& req) { return autoTag_->handleRescan(req); });
#else
    r.get("/api/v1/autotag/status", [](auto&) {
        return jsonResponse(200, R"({"enabled":false,"status":"compiled_out"})");
    });
    r.post("/api/v1/autotag/rescan", [](auto&) {
        return jsonResponse(200, R"({"enabled":false,"status":"compiled_out"})");
    });
#endif
}
```

### Your task
Respond to the PR author's questions and provide your architectural review of the PR.
