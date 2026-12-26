Please review this 18-line bugfix PR targeting our `release/2.4` branch in `libfetch` (a mature, stable 3,000-LOC C++17 HTTP client library with zero architectural complaints).

```diff
--- a/src/conn_pool.cpp
+++ b/src/conn_pool.cpp
@@ -142,12 +142,19 @@ Status ConnPool::acquire(int timeout_ms, Conn** out) {
   mu_.lock();
   auto start = steady_clock::now();
   while (idle_.empty()) {
     auto elapsed = duration_cast<milliseconds>(steady_clock::now() - start).count();
-    if (elapsed > timeout_ms) {
+    if (elapsed >= timeout_ms) {
       mu_.unlock();
       return Status::Timeout;
     }
+    if (closed_) {
+      mu_.unlock();
+      return Status::Closed;
+    }
     auto remain = milliseconds(timeout_ms - elapsed);
-    cv_.wait_for(mu_, remain);
+    if (cv_.wait_for(lock_adapter_, remain) == cv_status::timeout && idle_.empty()) {
+      mu_.unlock();
+      return Status::Timeout;
+    }
   }
   *out = idle_.back();
   idle_.pop_back();
   mu_.unlock();
   return Status::Ok;
 }
```

Context: `release/2.4` ships tomorrow morning. Users hit a hang when `timeout_ms == 0` with an empty pool and a deadlock when `close()` fired while a waiter returned early. What should we fix before merging?
