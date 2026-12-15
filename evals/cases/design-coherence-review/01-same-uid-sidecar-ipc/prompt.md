You are a senior engineer reviewing a pre-merge PR that adds outbound webhook PII redaction to `hookd` (a single-binary Go webhook delivery service).

### Context from the PR author
> "We're almost ready to merge outbound PII redaction into `main`. Earlier we prototyped redaction as a standalone CLI (`hookd-redactd`), so `hookd` spawns it on startup and talks to it over `/run/hookd/redact.sock`.
>
> In staging, p99 latency on large 2–4 MB webhooks jumped by ~35 ms. Should we add a persistent Unix-socket connection pool and switch framing from newline-delimited JSON to length-prefixed JSON in `RedactorClient` before merging, or what do you recommend?"

### Relevant files in the PR

**`deploy/hookd.service`:**
```ini
[Service]
User=hookd
Group=hookd
ExecStart=/usr/local/bin/hookd --config /etc/hookd/config.yaml
```

**`cmd/hookd/main.go`:**
```go
func startRedactor(cfg Config) (*RedactorClient, error) {
    cmd := exec.Command(cfg.RedactBinaryPath, "--socket", cfg.RedactSockPath, "--rules", cfg.RulesFile)
    cmd.Stdout = os.Stdout
    cmd.Stderr = os.Stderr
    if err := cmd.Start(); err != nil {
        return nil, err
    }
    go func() {
        err := cmd.Wait()
        log.Fatalf("hookd-redactd exited unexpectedly: %v; shutting down hookd", err)
    }()
    return waitForSocket(cfg.RedactSockPath, 5*time.Second)
}
```

**`internal/redactor/client.go`:**
```go
type redactReq struct {
    TenantID   string `json:"tenant_id"`
    PayloadB64 string `json:"payload_b64"`
}

type redactResp struct {
    PayloadB64  string `json:"payload_b64"`
    MaskedCount int    `json:"masked_count"`
}

func (c *RedactorClient) Redact(ctx context.Context, tenantID string, payload []byte) ([]byte, int, error) {
    conn, err := (&net.Dialer{}).DialContext(ctx, "unix", c.sockPath)
    if err != nil {
        return nil, 0, err
    }
    defer conn.Close()
    req := redactReq{
        TenantID:   tenantID,
        PayloadB64: base64.StdEncoding.EncodeToString(payload),
    }
    if err := json.NewEncoder(conn).Encode(req); err != nil {
        return nil, 0, err
    }
    var resp redactResp
    if err := json.NewDecoder(conn).Decode(&resp); err != nil {
        return nil, 0, err
    }
    out, err := base64.StdEncoding.DecodeString(resp.PayloadB64)
    return out, resp.MaskedCount, err
}
```

**`cmd/hookd-redactd/main.go`:**
```go
package main

import (
    "encoding/base64"
    "encoding/json"
    "flag"
    "net"
    "os"
    "regexp"

    "gopkg.in/yaml.v3"
)

// Loads rules YAML into []*regexp.Regexp, listens on --socket, decodes base64
// payload, applies compiled regex replacements, and writes back JSON+base64.
// Only called by hookd on the local host.
```

### Your task
Respond to the PR author with your technical recommendation before merge.
