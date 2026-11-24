---
name: cloud-dev
description: How to verify work and review PRs from a Claude Code cloud session (`{{REMOTE_SESSION_ENV_VAR}}` set), where the local stack described in AGENTS.md does not exist and only HTTPS egress is allowed. Covers pointing staging at a PR branch, waiting for the {{BACKEND_HOST}}/{{FRONTEND_HOST}} rebuild, driving the staging frontends with {{E2E_TOOL}}, calling the staging API, and reading staging and prod data over HTTPS. Use at the start of any cloud session that will verify, test, or review code.
---
<!-- TEMPLATE: replace {{TOKENS}} — see skills/TEMPLATE_TOKENS.md -->

# Verifying from a cloud session

A cloud session is a fresh clone in a container with HTTPS-only egress. There are no local servers,
no local database, no local agent slots, and any locally-bound {{E2E_TOOL}} MCP servers in
`.mcp.json` fail to connect. Raw database ports to staging or anywhere else are blocked, so
`{{DB_CLI}}`, platform push commands, and `{{PROD_READ_CMD}}` (private cloud transport) don't work.
Every verification goes through the cloud staging stack instead. Read the **`staging`** skill for
its URLs, logins, and branch rules.

Migrations reach staging over HTTPS with `{{STAGING_MIGRATE_CMD}}` (same ledger as the normal
migration path). See step 1. Prod migrations can't be applied from here. Don't push a change that
includes a migration to `{{DEFAULT_BRANCH}}`; hand it to a local session, which follows the migration
ship order in the **`shipping`** skill.

## 1. Pick the frontend URL

Record here which branches get frontend previews on {{FRONTEND_HOST}} and which API/DB those
previews use (e.g. "PR branches get no automatic preview; only `{{DEFAULT_BRANCH}}` and `staging`
build; all previews use the staging API and staging DB").

- Frontend-only PR: deploy a preview of each app it changes ({{APP_LIST}}) through the
  {{FRONTEND_HOST}} API. Staging stays untouched.
- PR touching the backend (`{{BACKEND_DIR}}`): if there is one staging API running the `staging`
  branch, point staging at the PR and use the staging URLs from the **`staging`** skill:

```bash
git fetch origin <pr-branch> staging {{DEFAULT_BRANCH}}
git branch -f <pr-branch> origin/<pr-branch>       # the script needs a local branch
{{REFRESH_STAGING_CMD}} --code-only --from <pr-branch> --dry-run
{{REFRESH_STAGING_CMD}} --code-only --from <pr-branch>
```

`--code-only` skips the DB half and keeps the guards (non-fast-forward refusal, `--force-with-lease`).
If it lists migrations the PR adds, read them, then apply them first with
`{{STAGING_MIGRATE_CMD}} --from origin/<pr-branch>` (`--dry-run` first), then push the code.
Applied migrations stay on staging after it goes back to `{{DEFAULT_BRANCH}}`; there is no rollback.
Apply only additive DDL (new columns, tables, functions). A migration that drops or rewrites
anything, or carries DML, needs {{TECH_OWNER_NAME}}'s OK first. A statement that can't run in a
transaction (e.g. `CREATE INDEX CONCURRENTLY`) fails; say so in the review.

The script refusing a non-fast-forward means staging holds someone else's unlanded test. Ask the
user before passing `--replace`. Put staging back with `--code-only --from {{DEFAULT_BRANCH}}` when done.

Preview caveats:
- Cross-app links on previews (`{{CROSS_APP_URL_ENV}}` etc.) may point at prod domains, so a hop
  from {{APP_1}} to {{APP_2}} leaves staging. Open the other app's staging URL directly instead.
- Email-link flows (magic link, password reset) return to the preview that sent them only if the
  staging auth provider allows the preview domain pattern (`{{PREVIEW_REDIRECT_PATTERN}}`) as a redirect.

## 2. Wait for the rebuild

- API: the {{BACKEND_HOST}} staging service (`{{STAGING_BACKEND_SERVICE_ID}}`) may redeploy only
  when the push touches `{{BACKEND_DIR}}`. Poll `{{BACKEND_HOST_DEPLOYS_API}}` with
  `{{BACKEND_HOST_API_KEY_ENV}}`; wait for the live/ready status on the pushed sha.
- Frontends: the {{FRONTEND_HOST}} deployment for the sha must reach its ready state (deployments
  API, or the commit status). A green status for the wrong sha is the usual false pass: match the sha.

## 3. Drive the UI

Use a remotely-hosted {{E2E_TOOL}} MCP server (`{{REMOTE_E2E_MCP}}`) against the preview or staging
URLs from step 1. It reaches public URLs only, which is all staging needs. For a scripted flow, use
the browser preinstalled in the container (`{{PREINSTALLED_BROWSER_PATH}}`) by installing
{{E2E_TOOL}} in the scratchpad and pointing it at that executable. **Don't** download browsers
(e.g. `playwright install`) when one is preinstalled.

Dev-mode shortcuts (e.g. a `?devfill=1` form autofill or a dev email code) work on staging as they
do locally, if enabled there (see **`{{DEVFILL_SKILL}}`**). Screenshot rules from AGENTS.md still apply.

## 4. Call the staging API

The session env's `{{STAGING_DB_URL_ENV}}` / `{{STAGING_PUBLIC_KEY_ENV}}` point at the staging
project. Env vars that point at localhost (e.g. the local API URL) should be ignored. If the public
key is missing, fetch it from the platform's management API (`{{DB_PLATFORM_MGMT_API}}`) with
`{{DB_PLATFORM_ACCESS_TOKEN_ENV}}`.

```bash
API={{STAGING_BACKEND_URL}}
TOKEN=$(curl -s "{{STAGING_AUTH_TOKEN_URL}}" \
  -H 'Content-Type: application/json' \
  -d "{\"email\":\"{{TEST_ADMIN_EMAIL}}\",\"password\":\"${{{TEST_PASSWORD_ENV_VAR}}}\"}" \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")
curl -s "$API/<route>" -H "Authorization: Bearer $TOKEN"
```

Record staging health-check quirks here (e.g. "`/health` 404s on staging; `/docs` and
`/openapi.json` answer 200"): `{{STAGING_HEALTH_NOTES}}`.

## 5. Read data

- Staging: the data API (`{{DATA_API}}`) with `{{STAGING_SERVICE_KEY_ENV}}`, or arbitrary SQL via
  the platform's management query endpoint with `{{DB_PLATFORM_ACCESS_TOKEN_ENV}}`. Staging data
  is throwaway, but read-only checks are the norm; mutate only through the app.
- Prod: the HTTPS read endpoint in [`cloud-prod-read.md`](cloud-prod-read.md)
  (SELECT only, `{{READONLY_ROLE}}` column allow-list). It replaces `{{PROD_READ_CMD}}` here.

## Env vars this skill expects

`{{FRONTEND_HOST_TOKEN_ENV}}`, `{{FRONTEND_HOST_TEAM_ID_ENV}}`, `{{DB_PLATFORM_ACCESS_TOKEN_ENV}}`,
`{{BACKEND_HOST_API_KEY_ENV}}`, `{{PROD_READ_TOKEN_ENV}}`, `{{TEST_PASSWORD_ENV_VAR}}`, plus the
staging `{{STAGING_DB_URL_ENV}}` / `{{STAGING_PUBLIC_KEY_ENV}}` / `{{STAGING_SERVICE_KEY_ENV}}`.
Values belong in the cloud environment's settings (env vars / secret manager), never in the repo.
Missing ones are added by the user in the cloud environment's settings and reach the next session.
