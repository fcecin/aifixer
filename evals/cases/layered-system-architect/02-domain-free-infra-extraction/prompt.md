You are reviewing the architecture of `forge`, a portable scripting runtime that ships a standard library (`base/lib/`) plus an optional cloud-compute plugin (`base/lib/vault/`).

### What happened during rapid prototyping
While building a local graphical Writer Studio (`forge-vault studio`) for a blogging app running on `vault`, three pieces of infrastructure grew up tangled together:

1. **Dashboard toolkit pushed into rich editorial UI:**
   `base/lib/dashkit/` is a declarative, zero-HTML widget toolkit built for live operational dashboards (status meters, log panes, quick forms). The team tried to build the Writer Studio inside `dashkit`, and users hated it — the post editor rendered as a tiny cramped form box that looked like an issue-tracker ticket rather than a clean full-viewport writing canvas.
2. **Domain-coupled local HTML app host:**
   To fix the Writer Studio UX, a developer prototyped `base/lib/apphost/` (a local loopback HTTP/WebSocket server hosting custom HTML/CSS/JS apps with a tiny browser bridge `forge.js`). However, because it was built while working on `vault`, `base/lib/apphost/web/shell.js` renders the `vault` credit balance, node latency, and CPU mining gear strip directly in the outer frame, and `base/lib/apphost/` duplicates the C99 loopback HTTP/WS server that `base/lib/dashkit/` already compiles.
3. **Detached background process listing trapped inside `forge-vault`:**
   Because running `forge-vault studio` used to hang the user's terminal, the team added detached startup and a process directory at `~/.forge/vault/run/<app>-<pid>.json`, exposed only via `forge-vault app ps`, `forge-vault app open`, `forge-vault app logs`, and `forge-vault app stop`. Now users also want to detach plain background scripts, `dashkit` monitors, and headless daemons — none of which are `vault` apps or even webapps.

### Proposal from the PR author
> "Before shipping, here's my cleanup plan:
> 1. Add raw `<style>` and arbitrary HTML injection escape hatches to `dashkit` widgets so we only have one UI toolkit (or keep `apphost` as a `vault`-only thing and add a `showVaultBar: false` config option inside `base/lib/apphost/web/shell.js` for non-vault apps).
> 2. Add a `--non-vault` flag to `forge-vault app ps|stop|logs`, OR build a resident `forged` supervisor daemon over a Unix socket to manage all background processes.
>
> Which option should I go with?"

### Your task
Critique the PR author's options and lay out the clean architectural separation across `base/lib/`.
