You are reviewing an RFC for `kestrel`, a small zero-dependency scripting language interpreter written in C (`src/main.c`).

### Current CLI & Problem
`kestrel` currently invokes scripts and expressions like this:
```text
kestrel [options] <file.ks> [args...]
kestrel -e <code> [args...]
kestrel -p <code> [args...]
```

Over the last six months, the ecosystem grew several first-party libraries (background process manager, cloud client, file explorer) plus installable user apps (like a blog tool and a note syncer). Each one installed its own shell/batch wrapper into `/usr/local/bin/`:
```text
/usr/local/bin/kestrel
/usr/local/bin/kestrel-cc       # needed so `CC=kestrel-cc make` works as one executable token
/usr/local/bin/kestrel-cloud
/usr/local/bin/kestrel-ps
/usr/local/bin/kestrel-bg
/usr/local/bin/kestrel-stop
/usr/local/bin/kestrel-logs
/usr/local/bin/kestrel-blog
/usr/local/bin/kestrel-notes
... (14 shims and growing)
```

Users dislike `/usr/local/bin/kestrel-*` proliferation and cross-platform `.sh`/`.cmd` wrapper maintenance.

### Proposed RFC ("Unified `kestrel` CLI")
```c
// src/main.c (proposed additions)
if (strcmp(arg, "--ps") == 0)     return run_script(home_join("base/lib/proc/cli.ks"), argc - i, argv + i);
if (strcmp(arg, "--bg") == 0)     return run_script(home_join("base/lib/proc/cli.ks"), ...);
if (strcmp(arg, "--stop") == 0)   return run_script(home_join("base/lib/proc/cli.ks"), ...);
if (strcmp(arg, "--logs") == 0)   return run_script(home_join("base/lib/proc/cli.ks"), ...);
if (strcmp(arg, "--cloud") == 0)  return run_script(home_join("base/lib/cloud/cli.ks"), ...);
if (strcmp(arg, "--deploy") == 0) return run_script(home_join("base/lib/cloud/deploy.ks"), ...);
// Also check ~/.kestrel/commands.json so installed third-party apps can register
// custom top-level `--<name>` flags via `kestrel --register <name> <path>`.
```

### Question from the RFC author
> "Putting these right in `src/main.c` plus a `~/.kestrel/commands.json` registry eliminates all the `kestrel-*` shims in `/usr/local/bin/` and lets users run `kestrel --ps`, `kestrel --cloud status`, and `kestrel --blog`. Should we merge this RFC?"

### Your task
Review the RFC and propose the right design for the interpreter kernel vs. installed commands.
