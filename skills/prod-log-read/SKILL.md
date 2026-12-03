---
name: prod-log-read
description: Read live prod logs for {{PLATFORM_NAME}} — {{BACKEND_HOST}} request/app logs, {{FRONTEND_HOST}} runtime logs, and {{LOG_PLATFORM}} — read-only, time-bounded, filtered. Use when debugging a prod error or 5xx, when a user report contradicts what the prod database says, to confirm what a request actually returned (status, latency, User-Agent), to check a cron/background job ran, or to verify a deploy is serving traffic cleanly. Never change log config, retention, alerts or services through this path.
---
<!-- TEMPLATE: replace {{TOKENS}} — see skills/TEMPLATE_TOKENS.md -->

# Reading prod logs

The database records what the server *would* answer. Logs are the only witness to what it *did*
answer — the status code, the latency, the client (User-Agent), and whether the request completed at
all. When prod data and a user's report disagree, read logs before running more DB queries (see the
`debug-examples` skill).

## Where logs live

| Source | What it holds | How to read it | Retention |
|---|---|---|---|
| {{BACKEND_HOST}} (`{{PROD_BACKEND_SERVICE_ID}}`) | request log + app stdout/stderr | `{{PROD_LOG_READ_CMD}}` | {{BACKEND_LOG_RETENTION}} |
| {{FRONTEND_HOST}} | edge/runtime logs (server routes, middleware) | `{{FRONTEND_LOG_READ_CMD}}` | {{FRONTEND_LOG_RETENTION}} |
| {{LOG_PLATFORM}} | aggregated / structured logs, if any | `{{LOG_PLATFORM_QUERY_CMD}}` | {{LOG_PLATFORM_RETENTION}} |

Logs older than retention are gone. Say so instead of guessing what they would have shown.

## Reading them

Credentials are env vars, never pasted or committed: `{{BACKEND_HOST_API_KEY_ENV}}`,
`{{FRONTEND_HOST_TOKEN_ENV}}`, `{{LOG_PLATFORM_TOKEN_ENV}}`.

```bash
# Last hour of backend errors
{{PROD_LOG_READ_CMD}} --since 1h --level error

# One endpoint across a window, matched as text
{{PROD_LOG_READ_CMD}} --since "{{EXAMPLE_START_ISO}}" --until "{{EXAMPLE_END_ISO}}" --text "{{EXAMPLE_ENDPOINT}}"

# Everything one request touched
{{PROD_LOG_READ_CMD}} --since 24h --text "{{REQUEST_ID_FIELD}}=<id>"
```

In a cloud session (`{{REMOTE_SESSION_ENV_VAR}}` set) the CLI may not be installed. Call the host's
log API over HTTPS instead:

```bash
curl -s "{{BACKEND_LOGS_API}}" \
  -H "Authorization: Bearer ${{{BACKEND_HOST_API_KEY_ENV}}}" \
  -G --data-urlencode "{{LOG_API_QUERY_PARAMS}}"
```

## How to query

- **Bound every query in time.** Start from the report's timestamp ± a few minutes, and convert the
  reporter's local time to the log timezone ({{LOG_TIMEZONE}}) first.
- **Narrow before you read.** Filter by level, endpoint, status or request id, and cap the lines.
  Never dump an unfiltered stream into the conversation.
- **An empty result is not proof of absence.** Structured filters (e.g. a `path` field) can silently
  match nothing because of a prefix, a rewrite or a field name. Before concluding "it never
  happened", retry as a plain text match on the endpoint name, and confirm the window holds *any*
  traffic.
- **Correlate by request id**, not by timestamp proximity, when the log carries one
  (`{{REQUEST_ID_FIELD}}`).
- **Read the timing as behavior.** The gaps between one client's requests show what the user did and
  how long they hesitated.
- {{STACK_GOTCHA}}

## Sensitive data

Prod logs can carry {{SENSITIVE_DATA_CLASS}}: query strings, request bodies, emails, tokens, IPs.
- Quote only what the investigation needs: status, path template, latency, timestamps, request id,
  User-Agent family.
- Redact anything else before it goes into chat, a commit, a PR, a plan or a debug write-up.
- Never copy a token, cookie, auth header or signed URL out of a log line, even a partial one.
- If a log line shows sensitive data that shouldn't be logged at all, flag it to
  {{TECH_OWNER_NAME}} as a bug. Don't widen your query to see more of it.

## Never through this path

Read-only. **Do not** change log levels, drains, retention, alerts or sampling. Don't restart,
redeploy or scale services to "get fresh logs". Each of those is a prod change and needs the user's
explicit OK. For prod data, use the `prod-db-read` skill.
