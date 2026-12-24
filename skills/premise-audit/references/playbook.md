# Premise Audit Playbook

Concrete operating guide for running a cold multi-axis premise audit and wiring
its scanners into `tools/bughunt/` and `tools/asks/`.

---

## 1. The `bughunt` + `asks` Mash-Up Recipe

Use `tools/bughunt/` to run premise scanners and classic line-by-line bug
readers against the **same frozen, read-only git snapshot**, while `tools/asks/`
surfaces every breaking cut or architectural ruling in a live local web UI.

```bash
B="python3 <aifixer>/tools/bughunt/bughunt.py"
A="python3 <aifixer>/tools/asks/asks.py"
REPO="$PWD"
Q="$REPO/local/bughunt"
ASKS="$REPO/local/asks"
TREE="$HOME/tmp/$(basename "$REPO")-audit"

# 0. Ensure local/ is gitignored before creating any queue.
git check-ignore -q local/ || echo "local/" >> .git/info/exclude

# 1. Freeze a read-only snapshot of HEAD (no local/ notes leak into the tree).
$B snapshot create --repo "$REPO" --tree "$TREE"

# 2. Initialize the queue (copies BRIEF.md + PREMISE_*.md scanner templates).
$B init --queue "$Q" --tree "$TREE"

# 3. Write your 5-line Stage 0 thesis into $Q/THESIS.md, then instantiate
#    the three premise scanner prompts + optional line-by-line code slices.
for spec in \
  "P01:PREMISE_THEORIST.md" \
  "P02:PREMISE_SRE_CONSUMER.md" \
  "P03:PREMISE_COMPLEXITY_BENCH.md"; do
  id="${spec%%:*}"; tmpl="${spec#*:}"
  sed "s/@ID@/$id/g" "$Q/$tmpl" > "$Q/prompts/$id-1.md"
  $B add --queue "$Q" --id "$id" --cwd "$TREE" --prompt "$Q/prompts/$id-1.md"
done

# Optional: mount a real downstream consumer repo read-only for Axis B:
# $B add --queue "$Q" --id P02 --cwd "$TREE" --read /path/to/consumer \
#        --prompt "$Q/prompts/P02-1.md"

# Optional: add classic line-by-line BRIEF.md slices (A01, A02, ...) in the
# same queue so premise flaws AND concrete code bugs surface together!

# 4. Run the headless scanners in parallel (`--drain` exits cleanly when all jobs finish;
#    never write an improvised `while ... sleep ... touch stop` bash loop).
$B run --queue "$Q" --jobs 8 --drain
# Optional streaming wakeup while readers run (auto-persists $Q/events.cursor):
# $B events --queue "$Q" --once

# 5. Start the local decision board for breaking cuts / scope rulings.
#    Use `--wait-all` (exits when open=0 OR immediately on any NOTE/DISCUSS) or
#    `--once --settle 8` (coalesces rapid clicks, 0s delay on NOTE/DISCUSS).
#    Never wrap `asks.py` in an ad-hoc Python/bash loop that polls `open == 0`.
$A serve --dir "$ASKS" --repo "$REPO" --title "$(basename "$REPO") premise audit"
$A events --dir "$ASKS" --wait-all
# Inspect open cards and unanswered notes at any time:
# $A status --dir "$ASKS"

# 6. Triage incoming reports from $Q/new/, fix Pull-Thread waves locally,
#    queue Amputate/Collapse choices into $ASKS, and clean up the snapshot:
$B snapshot clean --repo "$REPO" --tree "$TREE"
```

### Quarantine Rules for Multi-Axis Runs

- **Premise scanners (`P01`, `P02`, `P03`) run cold:** Do NOT put prior
  verdicts, author anxieties, or private postmortems inside `DECIDED.md` or
  `THESIS.md`. `THESIS.md` states only the public claim being audited.
- **Keep `P01`, `P02`, `P03` independent during Stage 1:** Do not feed Axis A's
  output into Axis B or C before Stage 2; independent convergence is what makes
  Zone 1 findings trustworthy.
- **Line-by-line `BRIEF.md` readers complement premise scanners:** Premise
  scanners hunt existential, API-surface, consumer-fit, complexity, and
  benchmark-integrity flaws. Classic `BRIEF.md` readers hunt race conditions,
  error-path leaks, crash-consistency bugs, and boundary UB. Running both in
  one `bughunt` queue ensures you fix both the *right* system and its *bugs*.

---

## 2. The Narrow-Expressivity Invariant

Teams often defend a small or opinionated system by saying *"we intentionally
did not build a full query engine / general scheduler / dynamic plugin host."*
That trade-off is completely valid **if and only if** every operation the
system *does* offer keeps tight worst-case guarantees:

| Expressivity Choice | Legitimate Non-Goal | Unacceptable Defect (Pull Thread!) |
| --- | --- | --- |
| Ordered KV + secondary indexes (no SQL planner) | No ad-hoc joins or cost-based SQL optimizer | `O(N²)` startup sort, unbounded RAM `HashSet` in `verify()`, lock-held `O(K)` range deletes |
| Static compiled state-machine / workflow DSL | No dynamic runtime graph rewriting | Silent message drop on backpressure, `O(N)` linear scan per transition, broken cancellation |
| Append-only log / archive store | No in-place random record updates | `open(2)`/`close(2)` syscalls under global mutex, per-record `pread` without read-ahead, `O(S)` dir-fsync per dropped file |
| Zero-dependency CLI inspector | No interactive TUI or query language | `readFile()` loading multi-gigabyte logs into RAM just to print headers |

---

## 3. Hostile Benchmark Audit Checklist (Axis C)

Every headline performance number in a `README.md` or benchmark suite MUST be
checked against these seven distortion patterns:

1. **L2/L3-cache residency:** Looping over `i & 4095` or `< 10,000` hot keys
   reports CPU cache bandwidth, not data-structure or memory-subsystem scaling.
   Require a working set exceeding host L3 cache (`>= 500k` random keys or
   `>= 100 MiB`).
2. **Zero-work cleanup timing (`M = 0`):** Timing `snapshot + lookup + release`
   with zero mutations between acquire and release measures an atomic increment
   and decrement, hiding `O(M)` teardown stalls under lock when `M > 0`.
3. **RAM-disk durability illusion:** Running `fsync` benchmarks on `tmpfs`
   (`/tmp` or `/dev/shm` on many Linux hosts) measures syscall entry overhead,
   not storage media latency. Benchmarks MUST print the mount filesystem type
   and warn loudly when running on `tmpfs`.
4. **Under-capacity cache residency:** Benchmarking a 16-file archive against a
   64-entry FD cache (or 10 connections against a 64-connection pool) hides
   eviction thrashing and lock-held `open`/`close` stalls. Always include a row
   exceeding cache capacity (`> 2x` cache limit).
5. **Insert-only curves hiding overwrite cost:** Benchmarking fresh inserts on
   indexed collections skips prior-record reads, deserialization, and old-index
   diffing. Always pair fresh inserts with an overwrite workload.
6. **Early-exit query cherry-picking:** Measuring `intersect(..., limit = 20)`
   when 1 in 12 records matches stops after ~240 probes. Always include a
   skewed or zero-match intersection over the full dataset.
7. **Unmeasured RAM density:** Reporting ops/sec without RSS bytes per key or
   record hides 5x–10x allocator overhead (node bloat, per-key heap headers,
   unshrunk high-water-mark slot arrays, or empty-value allocations).

---

## 4. Convergence Matrix Worksheet (Stage 2)

After all three cold scanners finish, fill out this compact matrix before
writing any code or proposing any cuts:

```markdown
## Convergence Matrix — <project> @ <commit>

### Zone 1: Convergent Killers (Axis A + Axis B/C agree)
- [ID] <finding> | Cited by: A, B, C | Evidence: `file:line` | Track: Pull Thread / Amputate

### Zone 2: Theorist Purism vs. Production Pragmatism (Axis A only)
- [ID] <finding> | Theorist objection vs. empirical value | Track: Ask / Defend with Honesty

### Zone 3: Sound Premise, Broken Execution (Axis B/C only)
- [ID] <finding> | Complexity / RAM / Lock / Benchmark failure | Evidence: `file:line` | Track: Pull Thread

### Zone 4: Unproven or Premature Premise
- [ID] <finding> | Missing consumer proof or fatal adoption friction | Track: Back-Burner / Ask
```

---

## 5. Framing Breaking Cuts for `tools/asks/`

When routing Zone 1 or Zone 2 breaking cuts to `tools/asks/asks.py`, make every
ask answerable in 15 seconds:

- **Title:** Concrete action question (e.g. `"Remove scratch alloc/link/release API to eliminate lock-held O(N) scan?"`).
- **Body (`<= 12` lines):**
  - What exists today (`file:line`, LOC, call-site count in real consumers).
  - Exact cost it imposes (complexity, cognitive overload, maintenance burden).
  - What changes if cut vs. kept.
- **Options:** 2–3 concrete `--option KEY=LABEL=EFFECT` choices with `--pick`
  marking the recommendation (plus the built-in `t` "Discuss in terminal" tray
  when nuance requires live discussion).

---

## 6. Post-Surgery Cold Verification & Stopping Line

When pulling execution threads (Zone 3):
1. Group fixes into **thematic waves** (e.g., query/indexing, storage I/O,
   locking/teardown, memory density, CLI/benchmarks).
2. Commit locally after every verified wave (tests + relevant sanitizers).
3. After the final wave, run **one fresh cold verification auditor** over the
   combined diff (`<base>..HEAD`) to confirm:
   - Zero regressions in concurrency, crash safety, or public contracts.
   - Claimed complexity and RAM/key improvements actually hold in the code and
     updated honest benchmarks.
4. **Stop cleanly** once:
   - Every Zone 1/3 non-breaking defect is fixed and verified,
   - Every Zone 1/2 breaking cut is queued in `asks` for owner ruling,
   - Every Zone 4 premature project has a candid local postmortem, and
   - Remaining items are documented non-goals or marginal micro-optimizations.
