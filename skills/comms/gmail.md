# {{EMAIL_PROVIDER}}

Account: `{{TECH_OWNER_EMAIL}}` (default). Active alias `{{PRIMARY_EMAIL_ALIAS}}` lands here and
is the From address for new mail. Retired alias `{{RETIRED_EMAIL_ALIAS}}` may still deliver here —
recognize it on inbound, don't use it on outbound.
Second account: `{{AI_ASSISTANT_EMAIL}}` ({{AI_ASSISTANT_NAME}}) — same calls, refresh with its
`EMAIL`. It can send; see [email_as_ai.md](email_as_ai.md).
Scopes: `{{EMAIL_SCOPES}}` (e.g. read, send, modify, user email).
Get `$TOKEN` first — see [google-oauth.md](google-oauth.md).

## Common API calls

```bash
# Profile / sanity check
curl -s "{{EMAIL_API_BASE_URL}}/users/me/profile" -H "Authorization: Bearer $TOKEN"

# List recent messages
curl -s "{{EMAIL_API_BASE_URL}}/users/me/messages?maxResults=10" -H "Authorization: Bearer $TOKEN"

# Search ({{EMAIL_PROVIDER}} query syntax)
curl -s "{{EMAIL_API_BASE_URL}}/users/me/messages?q=from:someone@example.com+newer_than:7d" \
  -H "Authorization: Bearer $TOKEN"

# Message metadata (headers only)
curl -s "{{EMAIL_API_BASE_URL}}/users/me/messages/$ID?format=metadata&metadataHeaders=From&metadataHeaders=Subject&metadataHeaders=Date" \
  -H "Authorization: Bearer $TOKEN"

# Full message
curl -s "{{EMAIL_API_BASE_URL}}/users/me/messages/$ID?format=full" -H "Authorization: Bearer $TOKEN"

# Create a draft (raw = base64url-encoded RFC 822)
# Main account: drafts only. The user reviews/sends manually.
RAW=$(printf 'To: someone@example.com\r\nSubject: Hi\r\n\r\nBody here' | base64 | tr '+/' '-_' | tr -d '=\n')
curl -s -X POST "{{EMAIL_API_BASE_URL}}/users/me/drafts" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d "{\"message\":{\"raw\":\"$RAW\"}}"
```

## Sending

The main account is **drafts-only**. The user reviews and sends drafts manually.

`{{EMAIL_SEND_GATE_HOOK}}` (a pre-tool-use hook) blocks any send unless every account segment
(`users/<id>`) in the command is `{{AI_ASSISTANT_EMAIL}}`. This works because the provider rejects
an account id that doesn't match the token, so the URL reliably names the sender. A "current user"
alias (`users/me`) and an account held in a variable are blocked because the hook can't verify
them. {{AI_ASSISTANT_NAME}} sends per [email_as_ai.md](email_as_ai.md). To let another account
send, add it to that hook.

## Notes

- Confirm with the user before creating drafts or modifying labels.
- Recurring contacts and tone: [SKILL.md](SKILL.md) contact map, then
  [gmail-conversations.md](gmail-conversations.md).
