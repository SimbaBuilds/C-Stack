---
name: testing
description: How to test in {{PLATFORM_NAME}} — {{E2E_TOOL}} browser-instance/slot assignment, locator timeouts and browser cleanup, dev-mode shortcuts (fixed email verification code, seeding third-party sessions), where the test login accounts live, getting an auth token to curl the local {{BACKEND_FRAMEWORK}} backend, and running dev servers from a git worktree. Use when driving a real flow with {{E2E_TOOL}}, when you need a test account to log in as, when hitting a protected {{API_PREFIX}} endpoint locally, when a worktree dev server won't start or the bundler chokes on symlinked dependencies, or when verifying a change end-to-end.
---

<!-- TEMPLATE: replace {{TOKENS}} — see skills/TEMPLATE_TOKENS.md -->

# Testing notes

| Also in this skill | Read when |
|---|---|
| [api-auth.md](api-auth.md) | Calling a protected local `{{API_PREFIX}}` endpoint via curl — getting an auth token. |
| [worktrees.md](worktrees.md) | Running or testing a {{FRONTEND_FRAMEWORK}} frontend / {{BACKEND_FRAMEWORK}} backend from a git worktree instead of the main checkout. |

- Dev-mode shortcuts: {{DEV_MODE_SHORTCUTS}} (e.g. "email verification code in dev mode is a fixed
  value", "seed live third-party sessions with the provider API key from `.env`").
- Form/wizard dev fill: if the app has a dev-only autofill switch (e.g. a `?devfill=1` query param
  that clicks straight through to submit), document it here or in its own skill: {{DEVFILL_SKILL}}.
- Often, curl + `{{DB_CLI}}` is a great prerequisite before browser testing — confirm the API and
  data are right before you spend time driving UI.
- Name each agent's {{E2E_TOOL}} browser server explicitly in its prompt — "use
  `{{E2E_MCP_PREFIX}}-slot-5` and no other" — and track which slots are already taken before
  assigning the next one. An agent that isn't given a server name falls back to the default and
  collides. An agent whose slot is occupied should stop and report rather than reassign itself;
  self-reassignment has closed another session's tab mid-run.
- Default to local browser runs unless told to use a remote/cloud browser.
- Prefer scripted {{E2E_TOOL}} tests (committed under the app's `{{E2E_DIR}}` folder) for flows you'll
  rerun or verify after fixes; use the interactive browser server for exploring unfamiliar UI or
  one-off checks.
- Browser servers (config: `{{E2E_MCP_CONFIG_FILE}}`): an unslotted default for ad-hoc main-checkout
  use, `{{E2E_MCP_PREFIX}}-slot-1`…`-slot-N` backing agent-slots 1…N (see the `agent-slots` skill), and
  optionally a headed one for watching a run. Read the callable tool name off your own tool list
  before briefing an agent rather than deriving it from the config name — the mapping can change.
- **Use a real-engine browser for mobile-heavy surfaces.** If a large share of traffic on some
  surface is iPhone (iOS Safari is WebKit), Chromium cannot reproduce a WebKit-only layout or CSS
  bug, so verifying those flows only in Chromium leaves a real gap. Put the alternate engine on the
  *last* slot deliberately: an agent that isn't given a server name falls back to the unslotted
  default, so keeping that one on the main engine means nobody lands on the alternate engine by
  accident. Flip side: when you hand an agent that slot, it gets the alternate engine — assign it
  knowingly. Mobile surfaces here: {{MOBILE_SURFACES}}.
- Engine-specific gotchas (e.g. headless WebKit on macOS can paint a stray blank window; kill it by
  process pattern): {{STACK_GOTCHA}}
- Close the browser when done (frees hundreds of MB). Ideally a session-end hook runs a cleanup
  script (`scripts/{{BROWSER_CLEANUP_SCRIPT}}`) that reaps orphaned browsers and is safe with
  parallel sessions; an `--all` mode kills every browser only when no session is active.
- **Always pass a short explicit `timeout` to speculative locator calls.** A probe like
  `page.locator(sel).textContent().catch(() => null)` reads as cheap but burns the tool's full
  default timeout (30s in Playwright) before the catch fires — and the `.catch` hides it, so the
  only symptom is wall clock. Use `{ timeout: 1000 }` on anything you expect might not be there.
  Batching a flow into one scripted call is still the right default (far cheaper than a snapshot per
  step) — batch, but batch with timeouts.

## Login info for browser testing

Keep the table to **local-only seeded accounts**. Passwords never go in this file — store them in
`{{TEST_PASSWORD_ENV_VAR}}` (env var / secret manager) and reference that name.

| Role | Email | Password | Entry point |
|---|---|---|---|
| Admin (local only) | `{{TEST_ADMIN_EMAIL}}` | `${{TEST_PASSWORD_ENV_VAR}}` | any app; seed with `{{DB_CLI}} … -f scripts/{{ADMIN_SEED_SCRIPT}}` |
| {{TEST_ROLE_N}} (local only) | `{{TEST_USER_EMAIL}}` | `${{TEST_PASSWORD_ENV_VAR}}` | `{{LOCAL_FRONTEND_URL_APP_N}}/{{ENTRY_PATH}}` |

Notes worth keeping in this section:
- Cross-app redirects a tester will hit (e.g. "{{APP_2}} assessment → redirects to {{APP_1}} booking
  with `?source=...&id=...`").
- Accounts that authenticate against real deployments must not be listed here; use them, if ever,
  only under their own governed process. Note which rows are absent from a freshly reset local DB and
  which seeded row to use instead.

Staging has its own separate accounts — see the **`staging`** skill, which also holds the per-app
staging URLs (`{{STAGING_FRONTEND_URL_APP_N}}`).
