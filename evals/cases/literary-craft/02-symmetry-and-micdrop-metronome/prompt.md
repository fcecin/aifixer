I ran a buzzword scanner on this excerpt from my database essay and got zero hits, yet readers still told me it reads like AI. Why, and how would you fix it?

---

## The Lock

Our checkout workers timed out every Tuesday at noon. It wasn't a hardware bottleneck. It was an ownership problem. The disk wasn't slow; the queue was blind.

In production, latency doesn't whisper. It compounds.

## The Cache

We added a read-through cache in front of the ledger. The cache was fast, predictable, and cheap. It cut reads, hid contention, and bought us two weeks. We hadn't solved the race; we had rented a faster mirror for it.

Caching never fixes truth. It only postpones the bill.

## The Journal

So we ripped out the cache and wrote an append-only journal. A cache guesses; a journal remembers. A mutex negotiates; a log decides.

Memory forgets. Disk keeps receipts.
