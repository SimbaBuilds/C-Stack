---
name: staging
description: The full cloud staging replica of {{PLATFORM_NAME}} ({{BACKEND_FRAMEWORK}} on {{BACKEND_HOST}} + {{DB_PLATFORM}} DB + {{FRONTEND_HOST}} previews) that mirrors prod but is isolated from prod data, plus the persistent `staging` branch, the per-app staging URLs, the staging test logins, and how to refresh it with scripts/{{REFRESH_STAGING_SCRIPT}}. Use when testing end-to-end against staging, when you need a stable preview URL for external stakeholders, when you need a staging login, or when asked to refresh/update staging.
---

<!-- TEMPLATE: replace {{TOKENS}} — see skills/TEMPLATE_TOKENS.md -->

# Staging environment (full cloud replica, safe to test against)

There is a complete staging stack that mirrors prod but is fully isolated from the prod data:
- Backend (staging {{BACKEND_FRAMEWORK}}): `{{STAGING_BACKEND_URL}}` — hosted on {{BACKEND_HOST}}.
- Database (staging): `{{STAGING_DB_URL}}` on {{DB_PLATFORM}}. The staging backend points at this replica.
- Frontend: {{FRONTEND_HOST}} preview deployments are wired to the staging backend (which in turn uses the staging DB). So opening a preview URL for any frontend app exercises the full staging stack end-to-end.

**List every axis on which staging is NOT a replica of prod.** Read a staging result as evidence
about *your code*, not about the platform prod runs. Typical divergences to document (e.g. staging
on a managed DB service while prod is self-hosted):
- Migrations reach staging with `{{STAGING_MIGRATE_CMD}}` (via `{{REFRESH_STAGING_SCRIPT}}`) and reach
  prod with `{{MIGRATE_PROD_CMD}} up`. A migration passing on staging says nothing about the prod
  migration ledger — verify prod separately.
- Managed services may run a different version of a component (e.g. an API layer that caches the
  schema and reloads it on its own schedule). A new function being callable on staging is **not**
  proof prod has picked it up, and vice versa.
- Response limits / caps (e.g. a max-rows cap on API responses) may be fixed on one side and
  configurable on the other. Keep them equal — a divergence here breaks the one environment used to
  catch silent-truncation bugs. See `{{ROW_CAP_DOC}}`.
- Extensions and roles may differ (e.g. an HTTP-from-the-DB extension present on staging but absent
  on prod, so a scheduled job doing HTTP works on staging and silently no-ops on prod — see the
  **`migrations`** skill).
- {{STAGING_PROD_DIVERGENCE}}

Use this for prod-like end-to-end testing (including real button clicks / mutations) without touching real prod {{CUSTOMER_TERM}} or the prod database. Data and side effects there are safe/throwaway.

Payments on staging and on every preview are **test mode** ({{PAYMENT_PROVIDER}} test account); live keys exist only on each frontend project's production target and on the prod backend service. Payments driven through staging or a preview are test charges. Staging's webhook signing secrets belong to its own test-mode endpoints, so a live payment event can't be replayed into staging. (Key values live in {{SECRET_MANAGER}}, never in this file.)

## The `staging` branch is the whole stack's deploy pointer

Everything staging serves is built from the `staging` branch:
- The staging backend service on {{BACKEND_HOST}} (`{{STAGING_BACKEND_SERVICE_ID}}`) auto-deploys `staging` on commit, filtered to `{{BACKEND_DIR}}/**`.
- {{FRONTEND_HOST}} builds `staging` as a preview for {{APP_LIST}} (whitelisted in each app's deploy config, e.g. `{{FRONTEND_DEPLOY_CONFIG}}`), giving each project a stable branch alias that a custom domain can be pointed at.

So code does **not** have to be on `{{DEFAULT_BRANCH}}` to run on staging: commit on your branch and point staging at it (`{{REFRESH_STAGING_SCRIPT}} --from <branch>`). That is the pre-merge gate — verify on staging, then land on {{DEFAULT_BRANCH}}.

`staging` is a pointer, not a history: the script force-moves it, so it can sit ahead of, behind, or beside `{{DEFAULT_BRANCH}}`. Two consequences:
- **Never** commit directly to `staging`. Such a commit exists on no other branch and the next push destroys it.
- Staging is shared, and pointing it at your branch takes it away from whatever was there. The script refuses to drop commits that aren't in your branch unless you pass `--replace`. Put it back with `--from {{DEFAULT_BRANCH}}` when you're done.

`prod` is unaffected by any of this: the prod backend service (`{{PROD_BACKEND_SERVICE_ID}}`) tracks `{{DEFAULT_BRANCH}}`, and each frontend project's production target builds `{{DEFAULT_BRANCH}}`.

## Staging front-end URLs

| App | Branch alias |
|---|---|
| {{APP_1}} | {{STAGING_FRONTEND_URL_APP_1}} |
| {{APP_2}} | {{STAGING_FRONTEND_URL_APP_2}} |
| {{APP_N}} | {{STAGING_FRONTEND_URL_APP_N}} |

Gotchas worth recording here as they are discovered:
- A newly whitelisted app's alias 404s until `staging` first points at a branch carrying the
  whitelist, because the first build creates it.
- Keep every alias reachable unauthenticated so it is drivable by {{E2E_TOOL}} and shareable with an
  external stakeholder. If a host-level deployment-protection / SSO setting is on, the alias answers
  a redirect to the host's login page, which reads like a wrong hostname and isn't — check that
  setting before doubting the host.
- An app's own root redirect (e.g. `307 -> /<default-path>`) is not a gate; follow it to the 200.
- Make sure any "ignored build step" / skip-build logic never skips a `staging` build.
- {{STAGING_URL_GOTCHA}}

The staging backend's link-building env vars ({{STAGING_LINK_ENV_VARS}}) must point at those aliases,
not at the prod domains — otherwise staging emails and messages send recipients into prod.

## Staging logins

The shared staging password is in env var `{{STAGING_TEST_PASSWORD_ENV_VAR}}` / {{SECRET_MANAGER}} — never write it into this file.

| Account | Portal |
|---|---|
| {{STAGING_ADMIN_EMAIL}} | admin |
| {{STAGING_ROLE_N_EMAIL}} | {{STAGING_ROLE_N_PORTAL}} |
| {{STAGING_TENANT_2_EMAIL}} | second tenant, for cross-tenant isolation checks |

The staging DB password is in env var `{{STAGING_DB_PASSWORD_ENV}}` (also set on the staging backend service). Never commit it.

These are staging-only and live in the staging DB, **not** local and **not** prod — they are unrelated to the local test accounts in the **`testing`** skill, which authenticate against the local DB. Roles are as labelled by the account name; confirm against the portal if a permissions detail matters.

## Refreshing staging

DB migrations first, then the branch (guards and rationale in the script header):
```bash
scripts/{{REFRESH_STAGING_SCRIPT}} --dry-run          # preview the plan
scripts/{{REFRESH_STAGING_SCRIPT}}                    # push the branch you're on
scripts/{{REFRESH_STAGING_SCRIPT}} --from my-feature  # test a branch before it lands
scripts/{{REFRESH_STAGING_SCRIPT}} --from {{DEFAULT_BRANCH}}        # put staging back on {{DEFAULT_BRANCH}}
scripts/{{REFRESH_STAGING_SCRIPT}} --replace          # also overwrite commits staging has that yours doesn't
```
`{{STAGING_MIGRATE_CMD}}` may prompt for the staging DB password when run by hand; export `{{STAGING_DB_PASSWORD_ENV}}` (from {{SECRET_MANAGER}}) to run the script non-interactively, from an agent say. Prefer passing the password via env var over a CLI flag — some CLIs silently ignore a password flag and fail auth with a correct password.

A bare `git push origin <branch>:staging` rebuilds the backend and the previews but does **not** migrate the staging DB, so new code meets an old schema.

Running it from a git worktree — the natural place to hold the branch you're testing — works, but any git-ignored, per-directory CLI link/state (e.g. `{{DB_CLI_STATE_DIR}}`) is missing from a fresh worktree. The script should copy it from the primary checkout and say so; it only fails if that checkout has none either.
