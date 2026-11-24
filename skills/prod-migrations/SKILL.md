---
name: prod-migrations
description: Apply {{DB_ENGINE}} migrations to prod ({{DB_PLATFORM}} on {{CLOUD_PROVIDER}}) using the ledger-backed runner `{{MIGRATE_PROD_CMD}}`. Use when the user asks to apply/ship a migration to prod, check what's pending on prod, or baseline a restored stack. If prod is reachable only through a private transport, never bypass the runner with a direct `{{DB_CLI}}` connection or a platform push command. "Ship it" authorizes `up` for the shipped work's own migrations; anything else needs explicit user confirmation.
---
<!-- TEMPLATE: replace {{TOKENS}} — see skills/TEMPLATE_TOKENS.md -->

# Applying migrations to prod

Prod runs {{DB_PLATFORM}} on a **private** database reachable only via `{{PROD_DB_TRANSPORT}}`
(e.g. SSM to a host in the VPC), so there is no direct `{{DB_CLI}}` or platform push. The
ledger-backed runner ships migration files to that host (e.g. via object storage + the remote
command channel), runs them in a throwaway `{{DB_CLI}}` container, and applies only what's
unapplied, tracked in `{{MIGRATION_LEDGER_TABLE}}` (ideally the same table local uses).

Each migration's DDL and its ledger insert run in one transaction (e.g. `psql --single-transaction`).
That is why a migration file must **not** contain its own `BEGIN;` / `COMMIT;`: a file-level
`COMMIT;` closes that transaction early, the appended ledger insert then runs in its own, and the
two stop being atomic. The tell in Postgres output is the pair
`WARNING: there is already a transaction in progress` … `WARNING: there is no transaction in progress`.

```bash
{{MIGRATE_PROD_CMD}} status   # show pending vs applied
{{MIGRATE_PROD_CMD}} up       # apply pending, atomically, recorded
{{MIGRATE_PROD_CMD}} verify   # ledger rows never executed; files edited after apply
```

## Rules & guards

- **Never run `up` against prod without asking the user** (same rule as any prod mutation). Confirm first.
- `up` applies **ALL** pending migrations in timestamp order, not just yours. An unmerged or
  another session's migration sitting in your working tree WILL be applied. Always review `status`
  first and confirm only your intended migrations are pending.
- **Preflight guard:** `up` should refuse if any migration file isn't on `origin/{{DEFAULT_BRANCH}}`
  (unmerged/foreign), listing them. Remove anything that isn't yours or merge it first. The default
  flow (below) pushes to `{{DEFAULT_BRANCH}}` first, so `up` passes cleanly. An override flag
  (e.g. `{{ALLOW_UNMERGED_FLAG}}`) is break-glass only (e.g. an urgent hotfix you genuinely can't
  push first) and needs explicit user OK.
- `baseline <version>` marks all migrations ≤ `<version>` as applied **without running them**: a
  one-time backfill for a freshly restored stack (a restore dump often doesn't carry the ledger).
  Record here how far it has been run: `{{BASELINE_VERSION}}`. After that, normal use is just
  `status` / `up`.
- `up` should refuse when the schema is already populated but most of history is pending. That is
  the restored/rebuilt-stack shape, where replaying unscoped DML would rewrite live rows. Take
  `baseline` to the version the database actually contains; an override (e.g.
  `{{ALLOW_REPLAY_FLAG}}`) is only for when the current rows are genuinely disposable. Logic and
  rationale: `{{REPLAY_GUARD_SCRIPT}}`.
- If a data API caches the schema (e.g. PostgREST), make sure schema changes reload it
  automatically (e.g. DDL event triggers that notify it) or add the manual reload step here:
  `{{SCHEMA_RELOAD_STEP}}`.
- **After `up`, verify the objects exist on prod.** "Success" is not proof (see the `migrations` skill).

Migration file naming: real 14-digit UTC timestamp. Check for duplicate prefixes when multiple
agents/sessions are creating migrations; a collision silently no-ops the second file. Migrations
live in `{{MIGRATIONS_DIR}}`.

## Ship-it flow with a migration

**Push to `{{DEFAULT_BRANCH}}` first (default; keeps `up` passing the preflight with no per-run override decision):**
1. If app code depends on the new schema: push the **migration alone** to `{{DEFAULT_BRANCH}}` →
   `{{MIGRATE_PROD_CMD}} up` → verify → then push the dependent code. This lands the schema ahead
   of the code that reads it, avoiding a deploy race, while still satisfying the preflight.
2. If nothing depends on it (or there's no code change, e.g. a seed row): push everything to
   `{{DEFAULT_BRANCH}}` → `{{MIGRATE_PROD_CMD}} up` → verify.

Always plain `up`; the unmerged override is break-glass only (explicit user OK). Before applying,
confirm `{{MIGRATE_PROD_CMD}} status` lists only your intended migrations. Never sweep in another
session's pending migration.
