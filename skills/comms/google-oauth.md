# {{OAUTH_PROVIDER}} OAuth (shared by {{EMAIL_PROVIDER}} + {{DOCS_PROVIDER}})

One OAuth client and one token store serve both. `reauth.py` requests the email and docs scopes
together, so the two stay in sync.

Tokens: `{{OAUTH_TOKENS_PATH}}` (default: `skills/google-tokens.json`, git-ignored). Keep it
single-homed — if your repo mirrors skills into more than one directory, don't copy the token file
into each; `reauth.py` resolves it from one place so every mirror uses the same file. A secret
manager / `{{EMAIL_OAUTH_TOKEN_ENV}}` is a better home than a file when available.

Accounts (each a top-level key in the tokens file, same scopes):
- `{{TECH_OWNER_EMAIL}}` — default. Note any aliases that land in this inbox
  (`{{PRIMARY_EMAIL_ALIAS}}`, retired `{{RETIRED_EMAIL_ALIAS}}`).
- `{{AI_ASSISTANT_EMAIL}}` — {{AI_ASSISTANT_NAME}}. Use only when {{TECH_OWNER_NAME}} asks to read
  or draft from {{AI_ASSISTANT_NAME}}.

Client: loaded from env vars / secret manager, never written here.
- `client_id`: env var `{{OAUTH_CLIENT_ID_ENV}}`
- `client_secret`: env var `{{OAUTH_CLIENT_SECRET_ENV}}`

## Refresh an access token

Access tokens typically expire in ~1 hour. Refresh once per account, then reuse `$TOKEN` for the
rest of the session. Set `EMAIL` to the account you want.

```bash
EMAIL="{{TECH_OWNER_EMAIL}}"
TOKENS="{{OAUTH_TOKENS_PATH}}"
REFRESH=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))[sys.argv[2]]['refresh_token'])" "$TOKENS" "$EMAIL")

TOKEN=$(curl -s -X POST "{{OAUTH_TOKEN_URL}}" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "client_id=$(printenv {{OAUTH_CLIENT_ID_ENV}})" \
  -d "client_secret=$(printenv {{OAUTH_CLIENT_SECRET_ENV}})" \
  -d "refresh_token=$REFRESH" \
  -d "grant_type=refresh_token" | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")
```

## Re-authorization

If a refresh token is revoked or a scope is added, run `reauth.py` (this directory). It runs the
consent flow on `http://localhost:{{OAUTH_REDIRECT_PORT}}/oauth/callback` (that redirect URI must
be registered on the OAuth client) and writes results back to the token store under whichever
account you pick in the browser — so it also adds a new account.

## Notes

- The tokens file holds live secrets — do not paste it into chat output, and never commit it.
