---
name: agent-slots
description: Spin up isolated worktree + server stacks (own ports + {{E2E_TOOL}} browser instance) for parallel agents working in different terminals on {{PLATFORM_NAME}}. Use when running multiple agents concurrently that each need their own {{BACKEND_FRAMEWORK}} / {{FRONTEND_FRAMEWORK}} dev servers and browser, so they don't collide on the main checkout or the default ports ({{FRONTEND_PORTS}} / {{BACKEND_PORT}}).
---

<!-- TEMPLATE: replace {{TOKENS}} — see skills/TEMPLATE_TOKENS.md -->

# Parallel agent slots (`scripts/{{SLOT_SCRIPT}}`)

Parallel agents (different terminals) must **NOT** share the `{{DEFAULT_BRANCH}}` checkout. Each "slot" gets its own git worktree, its own backend + frontend ports, and a dedicated {{E2E_TOOL}} browser instance (e.g. an MCP server per slot). This also handles the known worktree-testing snags (see [worktrees.md](../testing/worktrees.md) in the `testing` skill).

```bash
scripts/{{SLOT_SCRIPT}} up     <slot> <branch> <app> [<app2> ...]
scripts/{{SLOT_SCRIPT}} attach <slot> <worktree-path> <app> [<app2> ...]
scripts/{{SLOT_SCRIPT}} down   <slot>        # (or: down all)
scripts/{{SLOT_SCRIPT}} status
```

- `<slot>` : `1..{{SLOT_COUNT}}` for `up`/`attach` (bounded by the browser-instance pool: slot N → `{{E2E_MCP_PREFIX}}-slot-N`).
  Optionally reserve the **last slot for an alternate browser engine** (e.g. WebKit for iOS-Safari
  checks) and make `up`/`attach` refuse it unless an explicit opt-in env var is passed. `down`/`status`
  should always accept every slot, reserved one included.
- `<app>`  : `{{APP_1}} | {{APP_2}} | ... | {{APP_N}}` (one or more)

## Why this exists (native worktrees aren't enough)

An agent harness's worktree isolation (e.g. the Agent tool's `isolation: worktree`) isolates **files
and git branch only**. Three resources stay global, and nothing in the harness allocates them:

| resource | what happens without a slot |
|---|---|
| ports | A backend that can't bind `{{BACKEND_PORT}}` dies loudly. Some frontend dev servers are worse — they silently auto-increment to the next free port, so the agent gets a server, just not the one it thinks. |
| {{E2E_TOOL}} browser instance | A fixed, named set of browser servers is shared by every in-process subagent. Two agents navigating at once interleave on one page — no lock, no error, no contention signal. |
| `{{FRONTEND_API_URL_ENV}}` | The frontend env file (`{{FRONTEND_ENV_FILE}}`) is usually untracked, so a worktree frontend copies it and points at `{{LOCAL_BACKEND_URL}}` — the **primary checkout's** backend. The agent drives its own frontend against someone else's backend, sees it work, and reports the change verified. |

The last one is the expensive failure: same class as a stale-backend-process trap, and a worktree
can't fix it. `attach` must rewrite that var to the slot's own backend port.

So the value isn't any one resource — it's that all three are **bound and co-numbered**. Slot 3
means backend `{{BACKEND_PORT}}+30` + frontend `<app base>+30` + `{{E2E_MCP_PREFIX}}-slot-3` + a
frontend configured to talk to that backend. One integer in an agent brief names a consistent tuple.

Corollary: `attach` is the real product and `up` is legacy — the harness manages worktree lifecycle
better, and a harness-side worktree GC (e.g. `{{WORKTREE_GC_SCRIPT}}`) typically only scans the
harness's own worktree folder, so slot-owned worktrees are orphans by construction. Reach for `up`
only when nothing else is creating the worktree.

Slots are isolated *serving stacks*, **not** isolated environments — the local {{DB_ENGINE}} is still
shared (see below).

## What a new slot is branched from

`up` creates a new slot's branch from **`origin/{{DEFAULT_BRANCH}}`** (after a fetch) — *not* from
your primary checkout's HEAD. So a fresh slot can differ from the tree you are looking at, in both
directions: your checkout is behind the remote and the slot runs code you have never seen, or you
have local commits not yet pushed and the slot is missing the change you spun it up to test.

`up` should print the base commit and warn when it diverges from the primary checkout, with the
commit counts each way. To branch from your checkout exactly instead:

```bash
SLOT_BASE=HEAD scripts/{{SLOT_SCRIPT}} up 5 feat/my-change {{APP_1}}
```

`SLOT_BASE` takes any ref (`HEAD`, `{{DEFAULT_BRANCH}}`, a tag, a sha) and is validated before the
worktree is created. A failed `git fetch` must not pass silently — warn that the base may be stale.
Reusing an existing worktree ignores `SLOT_BASE`; that branch is already checked out.

**Never pipe `up` or `attach`** (`| tail`, `| grep`). They launch servers that outlive the
command and hold the pipe open, so the reader blocks forever and it looks like a hang — the
servers are actually already up. Redirect to a file and `cat` it.
Make the script enforce this: `up`/`attach` exit with the redirect hint when stdout is a pipe
(`[[ -p /dev/stdout ]]`), since a warning in docs gets skipped when an agent runs the script directly.

## Prefer `attach` when the worktree already exists

Worktrees get created two ways, and **they don't know about each other**:

| | worktree location | ports / browser instance | GC'd by harness worktree GC? |
|---|---|---|---|
| Harness worktree isolation | `{{HARNESS_WORKTREE_DIR}}/agent-<id>` | **none** — the agent improvises | yes |
| `{{SLOT_SCRIPT}} up` | `../{{REPO_NAME}}-agent-worktrees/slot-N` | reserved per slot | **no** |

Ports and browser instances are one shared pool with a single allocator (this script), so an
improvising harness agent can land inside a slot's reserved band and fight it for the port.

So: let the harness create the worktree, then claim a slot's reserved ports/browser/servers for it —

```bash
scripts/{{SLOT_SCRIPT}} attach 3 {{HARNESS_WORKTREE_DIR}}/agent-<id> {{APP_2}} > /tmp/slot3.log 2>&1
```

`down <slot>` then frees the ports and stops the servers but **leaves an ATTACHED worktree alone** —
it belongs to the harness. A worktree the script created with `up` is **removed** by `down`. Use
`up` only when you need the script to create the worktree too.

If you're in a harness worktree *without* a slot, stay clear of every reserved band: use
**{{UNSLOTTED_BACKEND_PORT}}+** for the backend and **{{UNSLOTTED_FRONTEND_PORT}}+** for frontends.

## Port + instance allocation (per slot N)

- Backend: `{{BACKEND_PORT}} + N*10` (slot 1 → `{{BACKEND_PORT}}+10`)
- Frontend: `app_base + N*10`, where each app has its own base in `{{FRONTEND_PORTS}}`
  (`{{APP_1}}` base+10, `{{APP_2}}` base+10, … for slot 1; base+20 for slot 2; …)
- Browser instance: `{{E2E_MCP_PREFIX}}-slot-N` (slot 1 → `{{E2E_MCP_PREFIX}}-slot-1`)

Example: `scripts/{{SLOT_SCRIPT}} up 1 feat/my-change {{APP_2}}` → backend `{{BACKEND_PORT}}+10`,
`{{APP_2}}` on its base port +10, browser `{{E2E_MCP_PREFIX}}-slot-1`.

Pick a spacing (10 here) larger than the number of apps so bands never overlap.

## Boot cost

Measure it once and record it here — it decides whether keeping a warm worktree alive is worth the
trouble. Fill in: `{{SLOT_BOOT_COST}}` (e.g. "one app, cold slot: ~15 s from `up` to first request;
dependency-folder clone dominates and scales per app; warm worktree boots in a couple of seconds").

Typical finding: a cold slot is dominated by copying/cloning the frontend dependency folder per app,
run serially. Reusing a warm worktree saves tens of seconds, not minutes — don't contort a workflow
around keeping one alive.

## Readiness check

`up`/`attach` should poll readiness themselves and not print a `Slot N ready.` banner until every
server they started answers — so when the command returns, the stack is actually serving. Exit
non-zero if one never comes up; cap the wait with an env var (e.g. `SLOT_READY_TIMEOUT`, default 120s).

Only poll servers *that invocation launched*; a port reported as `ALREADY LISTENING` belongs to
someone else and is left alone. If you poll by hand, use the backend's real health endpoint,
**`{{HEALTH_ENDPOINT}}`** — verify the exact path. A guessed path (e.g. `/health`) that 404s makes a
`curl -f` wait-loop never exit even though the server came up immediately.

## Shared local DB — coordinate

The local {{DB_ENGINE}} is **SHARED** across all slots (same as harness worktrees):
- Never reset the DB during parallel work.
- Namespace test fixtures so slots don't clobber each other's data.
- Use unique (e.g. 14-digit timestamp) migration names in `{{MIGRATIONS_DIR}}` to avoid collisions.

## Orphaned listeners

Dev servers ({{FRONTEND_START_CMD}}, {{BACKEND_START_CMD}}) outlive `git worktree remove`, so a
torn-down slot can still hold its ports — and a later `up` on that slot will refuse to start over
them. Make `status` port-based so it lists these as `*** NO WORKTREE — orphaned listener(s)`;
reclaim with `down <slot>`.

Tear down when done: `scripts/{{SLOT_SCRIPT}} down <slot>` (or `down all`, which should also sweep
slots whose worktree is gone but whose ports are still held).

- {{STACK_GOTCHA}}
