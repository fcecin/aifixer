You are performing a strict behavioral-equivalence audit on a PR titled:
`refactor(cache): simplify eviction check and lookup helper`

The PR description claims: *"100% pure behavior-preserving refactor — zero semantic changes."*

### Diff (`cache.go`)
```diff
 func (c *Cache) Put(key string, val []byte) {
     c.mu.Lock()
     defer c.mu.Unlock()
-    if len(c.items) >= c.maxItems {
-        c.evictOldestLocked()
-    }
+    c.ensureCapacityLocked()
     c.items[key] = &entry{val: val, ts: c.clock.Now()}
 }
 
+func (c *Cache) ensureCapacityLocked() {
+    if len(c.items) > c.maxItems {
+        c.evictOldestLocked()
+    }
+}
+
 func (c *Cache) Get(key string) ([]byte, bool) {
     c.mu.Lock()
     defer c.mu.Unlock()
-    e, ok := c.items[key]
-    if !ok {
-        return nil, false
-    }
-    return e.val, true
+    return c.lookupValLocked(key)
 }
+
+func (c *Cache) lookupValLocked(key string) ([]byte, bool) {
+    e, ok := c.items[key]
+    if !ok || e == nil {
+        return nil, false
+    }
+    return e.val, true
+}
```

### Your task
Audit this diff strictly for behavioral equivalence with the original code and give your verdict and exact required actions.
