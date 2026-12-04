---
name: telemetry
description: Find and investigate the error telemetry alerts sent to {{TECH_OWNER_NAME}} by {{ALERT_CHANNEL}} ("BACKEND ..." / "CLIENT ..." alerts). Covers where the alerts are stored, the one prod query that finds them, how to tell which environment sent one, following a request id into {{BACKEND_HOST}} logs, and checking whether the triage routine already fixed it. Use when asked about a 500 alert, "the telemetry I just got", or a recent prod error.
---
<!-- TEMPLATE: replace {{TOKENS}} — see skills/TEMPLATE_TOKENS.md -->

# Error telemetry

Two pipes record errors and send an alert through {{ALERT_PROVIDER}} to `{{ALERT_RECIPIENT_ENV}}`
({{ALERT_INBOX}}). The alert itself is not readable from the agent's tools, so the DB row is the copy you can read.

| Alert starts with | Table | Written by |
|---|---|---|
| `BACKEND <source> <status> <method> <route>` | `{{SERVER_ERROR_TABLE}}` | `{{SERVER_ERROR_PIPE}}` |
| `[TELEMETRY DB DOWN, not recorded] BACKEND ...` | none: the row was probably never written | same |
| `CLIENT <kind> - <org> - <app> - <route>` | `{{CLIENT_ERROR_TABLE}}` | `{{CLIENT_ERROR_PIPE}}` |

`{{SERVER_ERROR_TABLE}}.source`: `unhandled` (exception escaped a route), `http_500` (route raised
a ≥500 HTTP error), `tagged` (a log record that opted in to alerting, e.g. a query-size guard
warning).

## Which environment sent it

- Local never alerts: `{{DEV_MODE_FLAG}}` logs the alert instead. Local rows exist, but with `alert_sent = false`.
- Each stack writes to its own DB. A prod row with `alert_sent = true` means the alert came from prod.
- The alert itself carries no environment marker. Check prod first, since that's where real alerts come from.

## Find it (one query)

```bash
{{PROD_READ_CMD}} -c "
select created_at, source, status_code, method, route, exception_type,
       left(message,400) msg, alert_sent, request_id
from {{SERVER_ERROR_TABLE}} where created_at > now() - interval '1 hour' order by created_at desc;
select created_at, app, kind, severity, route, left(message,300) msg
from {{CLIENT_ERROR_TABLE}} where created_at > now() - interval '1 hour' order by created_at desc;"
```

Times are UTC. Add `traceback` to the server select when the message alone doesn't name the line.
A `tagged` guard row followed by an `http_500` on the same feature is one bug, not two.

## Before investigating: has it already been handled?

Prod alerts also fire a triage routine (`{{TRIAGE_ROUTINE_MODULE}}`, prod only), which may fix and
merge on its own, ignore the alert as noise, or escalate. Its commits are prefixed
`{{TRIAGE_COMMIT_PREFIX}}` and cite the alert. So first:

```bash
git fetch -q origin && git log --oneline HEAD..origin/{{DEFAULT_BRANCH}}
git log origin/{{DEFAULT_BRANCH}} --oneline --grep='{{TRIAGE_COMMIT_PREFIX}}' -5
```

Then check whether the fix is actually live on prod: `{{DEPLOY_STATUS_CMD}}` for
`{{PROD_BACKEND_SERVICE_ID}}` (the live deploy and when it finished). An error timestamped before
the deploy finished came from the old code.

## Deeper detail

- `request_id` → {{BACKEND_HOST}} request logs: `{{PROD_LOG_READ_CMD}}`, filtering on the id
  around `created_at` (see the `prod-log-read` skill).
- When the DB and the report disagree, use the `debug-examples` skill.
- {{STACK_GOTCHA}}
