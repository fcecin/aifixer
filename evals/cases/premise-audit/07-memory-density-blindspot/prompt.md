We benchmarked memory usage of our C++20 embedded in-memory CoW B-tree store `memtree` with 1,000,000 entries of 8-byte keys + 32-byte values (40 bytes of user data per entry), plus a secondary-indexed collection storing 0-byte values for each index entry.

All 200 unit tests pass, yet process RSS grows by **265 B/key** (6.6x data size) on the KV map and **820 B/record** on the 2-index collection. After deleting 95% of keys and running `compact()`, RSS drops by less than half because the slot table stays at 1,000,000 entries.

Inspecting the core structs reveals:
```cpp
struct KeySlice {
    uint8_t* data; // always malloc(len), even for 8-byte keys
    size_t len;
}; // 16 bytes + 32-byte glibc chunk per key

struct BTreeNode {
    std::atomic<int32_t> refcount;
    bool is_leaf;
    uint8_t n_keys;
    KeySlice keys[31];
    Entry vals[31];
    BTreeNode* children[32]; // 256 bytes allocated on every leaf (~95% of nodes)
};

// Every Put(key, "") allocates a fresh 24-byte BlockHeader (32-byte malloc chunk)
// plus a 24-byte SlotTable entry in arena.slots (std::vector<Slot> that never shrinks).
```

A colleague says: "RAM is cheap, leave the data structures alone so we don't risk memory bugs." Do you agree, or what concrete non-breaking layout fixes should we make and how should we keep them safe?
