<!-- TEMPLATE: replace {{TOKENS}} — see skills/TEMPLATE_TOKENS.md -->
# Cloud prod read

Query the live production database, read-only, over HTTPS. No cloud account, no CLI, no local
setup: it works the same from a desktop app as from a terminal.

The token is read from the `{{PROD_READ_TOKEN_ENV}}` env var. Store the real value in the session
environment's settings or a secret manager. **Never commit it to the repo or paste it into chat,
even in a private repo.**

```bash
curl -s -X POST {{PROD_READ_ENDPOINT}} \
  -H "{{PROD_READ_TOKEN_HEADER}}: ${{{PROD_READ_TOKEN_ENV}}}" \
  -H 'Content-Type: application/json' \
  -d '{"sql":"select count(*) as n from {{EXAMPLE_TABLE}}"}'
# => {"rows":[{"n":1234}],"row_count":1}
```

## Limits
SELECT/WITH only, one statement, no semicolons, max {{PROD_READ_MAX_ROWS}} rows,
{{PROD_READ_TIMEOUT}} timeout. Writes are impossible on this path: the role holds SELECT and nothing else.

## What is readable
Fill in from the grants manifest, e.g. counts, statuses, dates, org/account records, orders,
invoices, and the primary key + one join key of the people table (`{{PERSON_TABLE}}.id`), so a
person joins to their related records via `{{PERSON_FK}}`.
- `{{READABLE_SURFACE_SUMMARY}}`

**Not** readable: {{SENSITIVE_DATA_CLASS}}, e.g. names, birth dates, phone, address, free-text
notes and narrative, signatures, document URLs, form answers, message and email bodies, and any
login or booking token. Also audit-log columns that quote edited values verbatim or record IP
addresses.
- `{{WITHHELD_SURFACE_SUMMARY}}`

The authoritative list is `{{GRANTS_MANIFEST}}`, one line per table. Read it rather than guessing.

To discover the schema without the repo, query the schema catalog (e.g. `information_schema.columns`)
through this endpoint. The database lists only the columns this role can read, so the result is
prod's live readable surface, with types. Query one table at a time, or group (e.g. with
`string_agg(column_name, ', ')`), to stay under the row cap:

```sql
select table_name, string_agg(column_name, ', ' order by ordinal_position) as cols
from information_schema.columns where table_schema = '{{APP_SCHEMA}}' group by 1
```

## Errors
- `403 permission denied for table X` is the privacy boundary doing its job, **not** a bug.
  Rewrite the query without the blocked column; **do not** ask {{TECH_OWNER_NAME}} to widen
  access to reach {{SENSITIVE_DATA_CLASS}}.
- `400 only SELECT/WITH queries are allowed` / `semicolons are not allowed`: rewrite as a single
  read query.
