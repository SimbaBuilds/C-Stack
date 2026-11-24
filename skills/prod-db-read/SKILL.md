---
name: prod-db-read
description: Read the live prod {{DB_ENGINE}} database ({{DB_PLATFORM}} on {{CLOUD_PROVIDER}}) as the restricted `{{READONLY_ROLE}}` role. Use when the user asks to query/inspect/count something in prod, debug a prod data issue, or verify prod state. Covers cloud sessions too, which read over HTTPS instead. {{SENSITIVE_DATA_CLASS}} columns are withheld by a DB-enforced column allow list, and writes are impossible via this path. Never mutate prod through this tool.
---
<!-- TEMPLATE: replace {{TOKENS}} — see skills/TEMPLATE_TOKENS.md -->

# Querying the prod database

Live prod runs on a **private** database reachable only via `{{PROD_DB_TRANSPORT}}` (e.g. SSM to a
host in the VPC). There is no direct `{{DB_CLI}}` connection.

In a cloud session (`{{REMOTE_SESSION_ENV_VAR}}` set) `{{PROD_READ_CMD}}` can't run (no cloud CLI or
credentials); use the HTTPS endpoint in [cloud-prod-read.md](../cloud-dev/cloud-prod-read.md) instead.

To read live prod, use `{{PROD_READ_CMD}}`. It runs a query over the private transport (resolves
the app host and database endpoint, runs `{{DB_CLI}}` in a throwaway container) as the restricted
**`{{READONLY_ROLE}}`** role. Its password lives in `{{SECRET_MANAGER}}` under
`{{READONLY_ROLE_SECRET_NAME}}`; never paste or commit it.

```bash
{{PROD_READ_CMD}} -c "select count(*) from {{EXAMPLE_TABLE}}"
{{PROD_READ_CMD}} -f path/to/query.sql
```

## Sensitive-data protection (DB-ENFORCED, not just policy)

`{{READONLY_ROLE}}` is SELECT-only (plus whatever is needed to read past row-level security, e.g.
`BYPASSRLS`), and reads only what `{{GRANTS_MANIFEST}}` allows: column-level and default-deny across
every table, with the most sensitive tables revoked outright (`{{FULLY_REVOKED_TABLES}}`).
{{SENSITIVE_DATA_CLASS}} such as names, contact details, free-text narrative, message bodies and
every live token are withheld. `permission denied` is the boundary working, **not** a bug: rewrite
without the column. Writes fail too. Still keep queries to counts / ids / status / timestamps out
of habit, and **never pull {{SENSITIVE_DATA_CLASS}} into output**.

Querying the schema catalog (e.g. `information_schema.columns`) as this role lists only the columns
it can read, so it shows prod's live readable surface; `{{GRANTS_MANIFEST}}` lists the withheld ones too.

## Writes

Never via this read tool. Use a migration (`{{MIGRATE_PROD_CMD}} up`; see the `prod-migrations`
skill) or an explicit, user-confirmed one-off (those use admin credentials over the private
transport). **Never mutate prod without asking the user.**
