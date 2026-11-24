# Calling {{BACKEND_FRAMEWORK}} endpoints locally (auth)

The {{BACKEND_FRAMEWORK}} backend uses {{AUTH_PROVIDER}} token (e.g. JWT) auth. Preferred workflow —
source a helper once, then use `$TOKEN` in subsequent calls:

```bash
source scripts/{{API_TOKEN_SCRIPT}}                          # default: local admin account
source scripts/{{API_TOKEN_SCRIPT}} "$TEST_EMAIL"            # custom account; password read from ${{TEST_PASSWORD_ENV_VAR}}
curl -s {{LOCAL_BACKEND_URL}}{{API_PREFIX}}/admin/... -H "Authorization: Bearer $TOKEN"
```

The helper should read the password from `{{TEST_PASSWORD_ENV_VAR}}` (env var or secret manager),
never from a command-line argument (it lands in shell history) and never from a committed file.

## Manual alternative

```bash
# Public client key for the local auth service (from the local stack's status output / env)
AUTH_PUBLIC_KEY=$({{AUTH_STATUS_CMD}})

TOKEN=$(curl -s "{{LOCAL_AUTH_TOKEN_URL}}" \
  -H "apikey: $AUTH_PUBLIC_KEY" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"{{TEST_ADMIN_EMAIL}}\",\"password\":\"${{TEST_PASSWORD_ENV_VAR}}\"}" \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

curl -s -X POST "{{LOCAL_BACKEND_URL}}{{API_PREFIX}}/{{ENDPOINT_PATH}}" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{ ... }'
```

Test-account emails and portals are in the login table in [SKILL.md](SKILL.md). Real passwords,
keys, and tokens belong in env vars / a secret manager and are never committed or pasted into chat.
