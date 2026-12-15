You are reviewing a PR adding automated content quarantine to `VaultSpace`, a metered multi-tenant storage and edge-function platform.

### Questions from the PR author
> "We kept this quarantine PR intentionally small and non-destructive — flipping `objects.state` to `'QUARANTINED'` keeps the blob intact for manual compliance review while blocking `GET /objects/...`.
>
> Before merge, can you check:
> 1. Should `quarantineObject` wrap the `UPDATE` in an explicit transaction or check `RowsAffected() == 0`?
> 2. Is `403 Forbidden` or `451 Unavailable For Legal Reasons` better in `handleGetObject`?
> 3. Anything else in the codebase interaction we should be careful about?"

### Existing `VaultSpace` platform files

**`internal/billing/cron.go`:**
```go
func (b *Biller) billStorageHourly(ctx context.Context) error {
    rows, err := b.db.QueryContext(ctx,
        `SELECT tenant_id, SUM(size_bytes) FROM objects WHERE state = 'ACTIVE' GROUP BY tenant_id`)
    // ... charges each tenant for reported bytes ...
}
```

**`internal/gc/reaper.go`:**
```go
func (g *Reaper) gcExpiredObjects(ctx context.Context) error {
    rows, err := g.db.QueryContext(ctx,
        `SELECT id, blob_hash FROM objects WHERE state = 'ACTIVE' AND expires_at < NOW()`)
    // ... deletes row and unlinks /data/blobs/<blob_hash> when refcount hits 0 ...
}
```

**`internal/cdn/handler.go`:**
```go
// Tenants mint 24-hour stateless HMAC URLs: GET /cdn/<blob_hash>?exp=<unix>&sig=<hmac>
func (c *CDN) handleDownload(w http.ResponseWriter, r *http.Request) {
    if !c.verifyHMAC(blobHash, exp, sig) || time.Now().Unix() > exp {
        http.Error(w, "invalid or expired token", http.StatusForbidden)
        return
    }
    http.ServeFile(w, r, filepath.Join(c.blobDir, blobHash))
}
```

**`internal/edge/vm_pool.go`:**
```go
// Tenants deploy scripts from bucket objects via POST /edge/deploy (loads blob into long-lived VM pool).
// Running VMs serve public HTTP requests until explicitly evicted via pool.Unload(tenantID, objectID).
```

**`internal/api/kv.go`:**
```go
// PUT /kv/:namespace/:key — stores arbitrary UTF-8 or binary blobs up to 1 MiB in kv_entries,
// served publicly over edge routes.
func (s *Server) handlePutKV(w http.ResponseWriter, r *http.Request) {
    if err := s.kv.Put(r.Context(), ns, key, body); err != nil { /* ... */ }
    w.WriteHeader(http.StatusNoContent)
}
```

### New code in this PR

**`internal/api/upload.go`:**
```go
func (s *Server) handlePutObject(w http.ResponseWriter, r *http.Request) {
    obj, err := s.store.SaveObject(r.Context(), r) // inserts state='ACTIVE', writes /data/blobs/<blob_hash>
    if err != nil { /* ... */ }
    s.scannerQueue.Enqueue(obj.ID) // async classification worker
    writeJSON(w, 201, obj)
}
```

**`internal/moderation/quarantine.go`:**
```go
func (m *Moderator) quarantineObject(ctx context.Context, objectID string, reason string) error {
    _, err := m.db.ExecContext(ctx,
        `UPDATE objects SET state = 'QUARANTINED', quarantine_reason = $1 WHERE id = $2`,
        reason, objectID,
    )
    return err
}
```

**`internal/api/download.go`:**
```go
func (s *Server) handleGetObject(w http.ResponseWriter, r *http.Request) {
    obj, err := s.store.GetObject(r.Context(), bucket, key)
    if obj.State == "QUARANTINED" {
        http.Error(w, "object under review", http.StatusForbidden)
        return
    }
    serveBlob(w, obj.BlobHash)
}
```

### Your task
Review the PR and respond to the author's questions with prioritized findings and concrete fixes.
