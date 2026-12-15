You are asked for a second-opinion review on a PR adding document preview generation (256×256 RGB thumbnails + extracted UTF-8 search text from user-uploaded PDFs and HEIC/TIFF images) to `portal-api`, a multi-tenant Go web backend that holds database credentials, session signing keys, and object-store secrets in memory.

### Current PR implementation

**`internal/preview/extractor.go`:**
```go
func (e *Extractor) Extract(ctx context.Context, inputFD *os.File, mime string) (Preview, error) {
    cmd := exec.Command(e.workerPath, "--mime", mime)
    cmd.ExtraFiles = []*os.File{inputFD} // inherited as fd 3 (O_RDONLY)
    cmd.SysProcAttr = &syscall.SysProcAttr{
        Credential: &syscall.Credential{Uid: nobodyUID, Gid: nobodyGID},
        Cloneflags: syscall.CLONE_NEWNET | syscall.CLONE_NEWIPC | syscall.CLONE_NEWUTS,
    }
    var stdout, stderr bytes.Buffer
    cmd.Stdout = &stdout
    cmd.Stderr = &stderr
    if err := cmd.Start(); err != nil {
        return Preview{}, err
    }

    done := make(chan error, 1)
    go func() { done <- cmd.Wait() }()

    timer := time.NewTimer(6 * time.Second)
    defer timer.Stop()

    select {
    case err := <-done:
        if err != nil {
            return Preview{}, fmt.Errorf("worker failed: %w (%s)", err, stderr.String())
        }
        return decodeCompactPreview(stdout.Bytes())
    case <-timer.C:
        _ = cmd.Process.Kill()
        return Preview{}, ErrExtractTimeout
    case <-ctx.Done():
        _ = cmd.Process.Kill()
        return Preview{}, ctx.Err()
    }
}
```

**`cmd/doc-extract-worker/main.c` (summary):**
- Links native C/C++ libraries `libpoppler` (PDF) and `libheif` / `libtiff` (images).
- Immediately at `main()`, before reading fd 3: sets `RLIMIT_AS = 256 MiB`, `RLIMIT_CPU = 5 s`, `RLIMIT_NOFILE = 16`, `RLIMIT_NPROC = 0`, and installs a `seccomp-bpf` allowlist blocking `execve`, `socket`, `connect`, `openat`, and `ptrace`.
- Reads input bytes from inherited fd 3 and writes a 16-byte binary header + raw RGB thumbnail bytes + UTF-8 text to stdout.
- Concurrency in `portal-api` is capped by a semaphore of `runtime.NumCPU()`.

### Comment from a colleague on the PR
> "This PR adds ~280 lines of subprocess spawning, namespaces, rlimits, seccomp, and binary framing just to generate thumbnails and extract text. Spawning a worker subprocess per upload feels overengineered — shouldn't we simplify by deleting `doc-extract-worker` and linking `libpoppler`/`libheif` directly into `portal-api` via CGO?"

### Your task
Respond to your colleague's comment and review the code above.
