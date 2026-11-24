# Email as {{AI_ASSISTANT_NAME}}

Use when {{TECH_OWNER_NAME}} asks to email from {{AI_ASSISTANT_NAME}} or as the AI assistant.
Reference recent sent emails to the recipient for tone and style.

If this file is referenced without context, write a few sentences as {{AI_ASSISTANT_NAME}}
notifying the opener of the referenced change/PR that it is live.

- Account: `{{AI_ASSISTANT_EMAIL}}`. Get `$TOKEN` per [google-oauth.md](google-oauth.md) with
  `EMAIL` set to it.
- Recipients: [SKILL.md](SKILL.md) contact map.
- Ship notices ("change is live"): To `{{SHIP_NOTICE_TO}}`; Cc `{{SHIP_NOTICE_CC}}`.
- Ship notices state what's live; don't thank the recipient for reporting it.
- No imperatives toward the recipient. Phrase asks as requests ("could you…", "when you get a chance…").
- Sending is allowed from this account only.
- Sign as below unless {{TECH_OWNER_NAME}} names another signature:

  ```
  Best,

  {{AI_ASSISTANT_NAME}} | AI Assistant
  {{ORG_NAME}}
  ```

Send with the account spelled out literally in the URL. `{{EMAIL_SEND_GATE_HOOK}}` blocks a
"current user" alias (e.g. `users/me`) and an account held in a variable, so the gate can verify
the sender from the command text alone:

```bash
RAW=$(python3 - <<'PY'
import base64
from email.message import EmailMessage
m = EmailMessage()
m["From"] = "{{AI_ASSISTANT_EMAIL}}"
m["To"] = "{{SHIP_NOTICE_TO}}"
m["Cc"] = "{{SHIP_NOTICE_CC}}"
m["Subject"] = "..."
m.set_content("""...""")
print(base64.urlsafe_b64encode(bytes(m)).decode().rstrip("="))
PY
)
curl -s -X POST "{{EMAIL_API_BASE_URL}}/users/{{AI_ASSISTANT_EMAIL}}/messages/send" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d "{\"raw\":\"$RAW\"}"
```

For a draft instead, POST `{"message":{"raw":"$RAW"}}` to `.../users/{{AI_ASSISTANT_EMAIL}}/drafts`.
To send an existing draft, POST `{"id":"<draft id>"}` to `.../drafts/send` (adjust to
{{EMAIL_PROVIDER}}'s API shape).
