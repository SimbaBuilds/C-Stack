---
name: migrations
description: Authoring {{DB_ENGINE}} migrations for {{REPO_NAME}}: file naming (a real 14-digit UTC timestamp, because a prefix collision silently no-ops), no BEGIN/COMMIT in the file when the runner wraps a transaction, authoring in a worktree, verifying after `up`, baseline/lock semantics, closing default grants on new tables and privileged functions, and prod specifics ({{SCHEDULER}} limits, {{IAC_TOOL}} apply checks). Use when writing, reviewing, or applying any migration. Ship order lives in the `shipping` skill; applying to prod lives in `prod-migrations`.
---
<!-- TEMPLATE: replace {{TOKENS}} — see skills/TEMPLATE_TOKENS.md -->

# Migrations

- Migration files live in `{{MIGRATIONS_DIR}}`. Name them with a real 14-digit UTC timestamp from
  `{{MIGRATION_TIMESTAMP_CMD}}` (e.g. `date -u +%Y%m%d%H%M%S`). **Never** hand-pick a rounded hour
  like `...180000`. If the prod ledger keys on the numeric prefix **alone**, two files sharing a
  prefix make the second a permanent silent no-op: `status` reports `pending=0`, `up` reports
  `Success`, and the DDL never runs. This has shipped before: a parallel session claimed the same
  rounded-hour prefix, the second migration was skipped, and only a manual check of prod for the
  objects caught it. Even if `{{MIGRATE_PROD_CMD}}` hard-fails on a version whose ledger name
  differs, rounded hours collide often enough that you should not rely on the guard.
- **No `BEGIN;` / `COMMIT;` in a migration file** when the runner already wraps each file plus its
  ledger insert in one transaction (e.g. `psql --single-transaction`). A file-level `COMMIT;` ends
  that transaction early, so the DDL and the ledger row stop being atomic. Use `SET LOCAL` /
  `SAVEPOINT` (or your engine's equivalent) if you need in-file scoping.
- Apply schema changes (ALTER, CREATE TABLE, DROP, etc.) by writing the migration file first, then
  applying it with `{{DB_CLI}}` against the file (e.g. `psql -f <migration_file>`), never as ad-hoc
  statements. Read queries and data inspection through `{{DB_CLI}}` are fine.
- Ship order for prod migrations: see the **`shipping`** skill.
- A migration that adds or widens an enum-like constraint (e.g. a CHECK list) must also rerun
  `{{GEN_ENUMS_CMD}}` and commit the regenerated enum files for the backend and each frontend in the
  same commit. {{CI_PROVIDER}} rebuilds the schema and fails the build on drift.
  - `{{GENERATED_ENUM_FILES}}`
- Author migrations in a **worktree**, not the shared `{{DEFAULT_BRANCH}}` checkout. Untracked files
  there are one parallel-session `git clean` / `reset --hard` away from being deleted.
- **After `up`, verify the objects on prod.** "Success" is not proof: a ledger row can exist with
  its DDL never executed, and `status` then reports `pending=0` forever. Use
  `{{MIGRATE_PROD_CMD}} verify` (or query prod for the new tables/columns/functions by hand) to list
  ledger rows that were never executed and files edited after being applied.
- `baseline` should require an explicit opt-in flag (e.g. `{{ALLOW_BASELINE_FLAG}}`). It marks
  migrations applied **without running them**: only for a restored or rebuilt stack, never to
  clear a stuck migration.
- Concurrent runs are serialized by a lock (e.g. a row in `{{RUNNER_LOCK_TABLE}}`); stale locks
  are taken over after a timeout. If a run reports the lock is held, wait. Don't work around it.

## New tables and privileged functions: close the default grants
- **Every new table**: add it to the read-only role's grants manifest (`{{GRANTS_MANIFEST}}`) and
  run `{{GEN_GRANTS_CMD}}` in the same commit; CI should fail on an unlisted table.
- **Every new table**: enable row-level security (or your engine's equivalent access policy) in
  the same migration that creates it. If a public/anonymous role (`{{PUBLIC_DB_ROLE}}`) holds
  table-level SELECT and the data API (`{{DATA_API}}`) is internet-facing with a public key in
  every frontend bundle, row-level security is the only thing standing between the table and the
  public internet. RLS on with no policies is deny-all, which is the right default.
- **Every privileged function** (e.g. Postgres `SECURITY DEFINER`): end the migration by revoking
  all from public and the client roles (e.g. `revoke all on function ... from public, {{PUBLIC_DB_ROLE}}, {{AUTHENTICATED_DB_ROLE}};`)
  plus a targeted `grant execute ... to {{SERVICE_DB_ROLE}};`. Many platforms' default ACLs grant
  EXECUTE to PUBLIC, so a migration silent about grants ships a world-callable function that
  bypasses row-level security. An audit once found most such functions in a codebase had been
  shipped this way.

## Prod specifics ({{DB_PLATFORM}} on {{CLOUD_PROVIDER}})
- Prod may be reachable only through a private transport (e.g. a bastion or SSM session to a
  private database). Apply migrations with the ledger-backed `{{MIGRATE_PROD_CMD}} status` / `up`:
  use the **`prod-migrations`** skill.
- Know which extensions prod lacks. If prod has no in-database HTTP or secrets extension
  (e.g. `pg_net` / `vault` on a managed RDS), in-database jobs ({{SCHEDULER}}, e.g. `pg_cron`)
  must be pure SQL (enqueue sweeps, expiry, compliance inserts). A job that makes an HTTP call
  belongs in an external scheduler (`{{EXTERNAL_CRON_SERVICE}}`, defined in `{{IAC_TOOL}}` and
  calling an internal backend route such as `{{INTERNAL_CRON_ROUTE}}`, authenticated with a key
  from `{{SECRET_MANAGER}}`). An HTTP-from-the-database job pattern that works locally can
  silently no-op on prod. Mark such legacy migrations deprecated in their header.
  - `{{STACK_GOTCHA}}`
- After `{{IAC_APPLY_CMD}}`, run a plan with a detailed exit code (e.g. `{{IAC_PLAN_CMD}} -detailed-exitcode`).
  A clean apply exits 0. Exit 2 means the apply was partial and your change is not actually live.
  Targeted applies (e.g. `-target`) include a target's dependencies, not the things that reference
  it, so they silently drop dependents. A past partial apply created a scheduler rule and its
  destination but left out the IAM policy allowing the invoke, so every firing failed with
  AccessDenied for 11 days before reaching the backend. This applies to any resource.
