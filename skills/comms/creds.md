# Credentials for every comms channel

All live secrets. Real values belong in env vars or a secret manager ({{SECRET_MANAGER}}), never
committed to the repo and never pasted into chat output. This file records only **where** each
secret lives and **how** to load it.

| Channel | Where | How to load |
|---|---|---|
| {{SMS_PROVIDER}} | `{{SMS_API_KEY_ENV}}` (env var / secret manager) | `SMS_KEY=$(printenv {{SMS_API_KEY_ENV}})` |
| {{EMAIL_PROVIDER}} + {{DOCS_PROVIDER}} | OAuth client in `{{OAUTH_CLIENT_ID_ENV}}` / `{{OAUTH_CLIENT_SECRET_ENV}}`; per-account refresh tokens in `{{OAUTH_TOKENS_PATH}}` (git-ignored) or `{{EMAIL_OAUTH_TOKEN_ENV}}` | see [google-oauth.md](google-oauth.md) |
| {{PUSH_PROVIDER}} | `{{PUSH_BOT_TOKEN_ENV}}` + `{{PUSH_CHAT_ID}}`; optional git-ignored `comms/telegram-config.json` skeleton | `bot_token` + `default_chat_id` keys |

If a secret is ever pasted into chat or committed, treat it as leaked and rotate it.
