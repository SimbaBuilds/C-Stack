# Testing a {{FRONTEND_FRAMEWORK}} frontend from a git worktree

Three known snags (all env/tooling, not app bugs):

1. **Hardcoded dev port.** The app's dev script may pin the port (e.g. `{{FRONTEND_START_CMD}}` pins
   one of `{{FRONTEND_PORTS}}`). To run on a different port, invoke the underlying dev server with an
   explicit port flag (`{{FRONTEND_DEV_PORT_CMD}} <port>`) instead of the package script.

2. **Dependencies folder: clone it, don't symlink it.** Some bundlers (e.g. Turbopack in recent
   Next.js) panic on a symlinked dependency folder that points outside the project root. Clone
   instead — a copy-on-write clone (e.g. APFS `clonefile` via `cp -Rc`, or a reflink copy on
   Btrfs/XFS) shares blocks, so it costs seconds and ~zero disk:

   ```bash
   {{DEPS_CLONE_CMD}} "$REPO/<app>/{{DEPS_DIR}}" "<worktree>/<app>/{{DEPS_DIR}}"
   ```

   **Do this before you build, not just before you run dev.** The production build is usually the
   pre-ship gate, and it hits the same failure. The tempting workaround — switching the build to a
   different bundler via a flag — may work, but it verifies a *different bundler than the one that
   ships*. Typecheck is identical either way, so it catches type errors fine; what it cannot catch
   is a bundler-specific build failure, which would then land on a `{{FRONTEND_HOST}}` deploy. A
   cloned dependency folder makes the worktree build bundler-identical to production, so prefer it.

   Reach for the alternate-bundler flag only where copy-on-write cloning isn't available, and say so
   in your report, since the gate is weaker there.

3. **No frontend env file.** Worktrees don't carry the untracked `{{FRONTEND_ENV_FILE}}`. Copy one in
   (and remove it during cleanup) or set the needed vars inline. Shell env overrides the file.

   **Know whether each app's `{{FRONTEND_API_URL_ENV}}` includes the API prefix.** If some apps
   expect the prefix (`{{API_PREFIX}}`) baked into the env value and others append it in a helper,
   a wrong value fails quietly: a bare origin makes every call 404 on a path that looks right in the
   logs (`/public/x` instead of `{{API_PREFIX}}/public/x`), and adding the prefix where the helper
   also adds it doubles it (`{{API_PREFIX}}{{API_PREFIX}}/...`).

   ```bash
   # apps that expect the prefix in the env value: {{APPS_WITH_API_PREFIX}}
   {{FRONTEND_API_URL_ENV}}=http://localhost:<backend-port>{{API_PREFIX}} {{FRONTEND_DEV_PORT_CMD}} <port>
   # apps whose helper appends it: {{APPS_WITHOUT_API_PREFIX}}
   {{FRONTEND_API_URL_ENV}}=http://localhost:<backend-port> {{FRONTEND_DEV_PORT_CMD}} <port>
   ```

   `{{SLOT_SCRIPT}}` should already write the right value per app; this is for hand-rolled servers.
   Full table and rationale: `{{API_URL_CONVENTION_DOC}}`.

## Worktree backend

Link or copy the backend env file and virtualenv/runtime deps from the main checkout and run
`{{BACKEND_START_CMD}}` on an alt port. The local {{DB_ENGINE}} is shared, so migrations applied from
either checkout are visible to both.

## Verifying edits

The user's servers on `{{FRONTEND_PORTS}}` / `{{BACKEND_PORT}}` watch the **main** checkout and will
NOT hot-reload worktree edits. Run the worktree's own dev servers on alt ports to verify your changes.
(`scripts/{{SLOT_SCRIPT}}` — see the `agent-slots` skill — automates all of the above.)

## Two worktree systems share one port pool — pick ports accordingly

Worktrees get created two ways, and they do **not** know about each other:

- `scripts/{{SLOT_SCRIPT}}` — worktrees in `../{{REPO_NAME}}-agent-worktrees/slot-N`, with
  **reserved** ports: backend `{{BACKEND_PORT}} + 10N`, frontend `<app base> + 10N`, plus the browser
  instance `{{E2E_MCP_PREFIX}}-slot-N` (read the callable tool name off your own tool list rather than
  deriving it).
- The harness's worktree isolation (e.g. Agent tool `isolation: worktree`) — worktrees in
  `{{HARNESS_WORKTREE_DIR}}/agent-<id>`, with **no** port or browser allocation at all. The agent
  improvises.

Nothing enforces the boundary, so an improvising harness agent lands inside a slot's reserved band
and fights it for the port. **If you are in a harness worktree, use {{UNSLOTTED_BACKEND_PORT}}+ for
the backend and {{UNSLOTTED_FRONTEND_PORT}}+ for frontends** — clear of every slot band — and never
assume a port is yours because it's free right now.

`scripts/{{SLOT_SCRIPT}} status` should list both systems plus any orphaned listeners (a dev server
outlives `git worktree remove`, so a dead slot can still hold its port). Check it before choosing
ports.

- {{STACK_GOTCHA}}
