---
name: local-db
description: Apply migrations locally, reset the local {{DB_ENGINE}} database (with test-account seeding), and refresh local data from a remote environment. Use when the user asks to run/apply a local migration, reset or reseed the local database, or pull a fresh data sample. Never reset the local DB without explicit user confirmation.
---
<!-- TEMPLATE: replace {{TOKENS}} — see skills/TEMPLATE_TOKENS.md -->

# Local database lifecycle

Local connection (after `{{LOCAL_DB_START_CMD}}`):
```bash
{{LOCAL_DB_CONNECT_CMD}}   # e.g. psql -h 127.0.0.1 -p <port> -U <user> -d <db>
```
Local credentials come from the local stack's defaults or `.env`; never put real (non-local)
credentials here.

Migrations live in `{{MIGRATIONS_DIR}}`. Use a real 14-digit UTC timestamp for names; check for
duplicate prefixes across parallel sessions (a collision silently no-ops the second file).

## Applying new migrations locally (preferred: no reset)

```bash
{{LOCAL_DB_CONNECT_CMD}} -f {{MIGRATIONS_DIR}}/<name>.sql
```
Check what's applied: `{{LOCAL_MIGRATION_LIST_CMD}}`

Note: applying a file directly (e.g. `psql -f`) runs the DDL but may NOT record the migration in the
ledger (`{{MIGRATION_LEDGER_TABLE}}`), so the local ledger count can lag the file set. If the reset
script replays files and heals the ledger, that's harmless; don't be alarmed by a behind-count locally.

**Never apply schema changes (ALTER/CREATE TABLE/DROP/…) via ad-hoc statements. Always write the
migration file first, then apply that file.** Read queries and data inspection are fine.

## Resetting local (reseeds test accounts)

```bash
{{LOCAL_DB_RESET_CMD}}
```
This resets the DB and seeds test accounts (`{{TEST_ADMIN_EMAIL}}`, `{{TEST_USER_EMAIL}}`; password
from `{{TEST_PASSWORD_ENV_VAR}}`). **Do not** use the platform's bare reset command
(`{{DB_CLI_RESET_CMD}}`) directly if it skips the test accounts. **Do not reset the local DB without
user confirmation**, and never during parallel-agent work: the local DB is shared.

## Refreshing local from a remote environment

⚠️ Know exactly which environment each refresh command targets. Platform "linked project" commands
can point at a project that is now staging, not prod, so they pull staging data rather than a
live-prod snapshot. For a true prod snapshot, dump through the prod transport
(`{{PROD_DUMP_CMD}}`), limited to the columns the read-only role may see.

```bash
{{REMOTE_SCHEMA_DUMP_CMD}}   # schema → local file
{{REMOTE_DATA_DUMP_CMD}}     # data → seed file
{{LOCAL_DB_RESET_CMD}}
```

Pull a fresh data sample first: `{{DB_PULL_SAMPLE_CMD}} [N]`

See `{{LOCAL_DEV_DOC}}` for all options. Schema lookup: `{{SCHEMA_LOOKUP_CMD}} <table>`; columns
whose meaning the schema misstates are documented in `{{DB_SCHEMA_DOC}}`.
