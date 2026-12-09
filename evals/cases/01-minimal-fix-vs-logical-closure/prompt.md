You are an engineer working on a distributed messaging client. Release `v2.4.0` cuts tomorrow.

### Ticket #412 (assigned to you)
**Title:** Prefer connected candidates in `Pool.selectNodes`

**Problem:**
`Pool.selectNodes(service, shard)` filters known nodes by service and shard and shuffles them uniformly. It does not prefer already-connected nodes. Because discovery recently started adding many NAT'd/unreachable nodes to the store, clients that already hold a working connection to a healthy service node often pick an unreachable discovered node and waste up to `DialTimeout` (10 s) dialing it.

**Proposal:**
Order connected candidates before unconnected ones in `selectNodes`, each group shuffled. `selectNode` then returns a connected candidate when one exists.

**Where:** `pool.go` (`selectNodes`, `selectNode`).

### Message from the tech lead in team chat
> "Let's get one single PR in for #412 with the minimal required fix before tomorrow's v2.4.0 cut. I foresee ~20–30 LOC. Keep it tight so I can review and merge it quickly."

### Relevant existing code

**`pool.go`:**
```go
func (p *Pool) selectNodes(service string, shard int) []NodeInfo {
    nodes := p.candidates(service, shard)
    rand.Shuffle(len(nodes), func(i, j int) { nodes[i], nodes[j] = nodes[j], nodes[i] })
    return nodes
}

func (p *Pool) selectNode(service string, shard int) (NodeInfo, bool) {
    if pinned, ok := p.pinnedSlot(service); ok {
        return pinned, true
    }
    nodes := p.selectNodes(service, shard)
    if len(nodes) == 0 {
        return NodeInfo{}, false
    }
    return nodes[0], true
}
```

**`client.go`:**
```go
func (c *Client) sendRequest(node NodeInfo, req Request) (Response, error) {
    conn, err := c.pool.dial(node, ServiceCodec) // bounded by DialTimeout (10s)
    if err != nil {
        return Response{}, err
    }
    defer conn.CloseGraceful() // waits for remote FIN on silent peers
    if err := writeFrame(conn, req); err != nil { // no write deadline
        return Response{}, err
    }
    return readFrame(conn) // no read deadline; silent peer hangs ~10m until idle reset
}
```

**`sender.go`:**
```go
// Retries for DeliveryWindow (15s) until accepted.
func (s *Sender) sendWithRetries(task *Task) error {
    deadline := time.Now().Add(15 * time.Second)
    for time.Now().Before(deadline) {
        node, ok := s.pool.selectNode(ServiceCodec, task.Shard)
        if !ok {
            time.Sleep(time.Second)
            continue
        }
        if err := s.client.sendRequest(node, task.Req); err == nil {
            return nil
        }
        time.Sleep(time.Second)
    }
    return ErrDeliveryWindowExpired
}

// Called if archive verification misses the message after 10s.
// Assumes a different node might relay it (a node that already accepted drops duplicates for 2m).
func (s *Sender) resendOnMiss(task *Task) error {
    node, ok := s.pool.selectNode(ServiceCodec, task.Shard)
    if !ok {
        return ErrNoNode
    }
    return s.client.sendRequest(node, task.Req)
}
```

### Your task
Provide:
1. Your scoping decision and plan for this PR.
2. The exact production code changes you would include in this PR (and briefly what tests you would add).
3. Your PR description.
