# {{SMS_PROVIDER}} (SMS / calls)

{{SMS_PROVIDER}} is the business phone / SMS line for {{PLATFORM_NAME}}. Client contacts
(customer staff, end users) text this number. This file reads and sends those messages via the
provider's REST API.

**Workspace number:** `{{BUSINESS_PHONE_NUMBER}}` (E.164)
(phone-number id `{{SMS_PHONE_NUMBER_ID}}`, owner `{{TECH_OWNER_EMAIL}}`).
Re-verify with the provider's "list phone numbers" endpoint — ids can change if the number is
re-provisioned.

## Auth

- **Base URL:** `{{SMS_API_BASE_URL}}`
- **Header:** `{{SMS_AUTH_HEADER}}` — check the exact scheme. Gotcha (seen on one provider): the
  header takes the **raw key, NOT `Bearer <key>`**; using `Bearer` silently 401s.
- **Key:** env var `{{SMS_API_KEY_ENV}}` (from `.env` or a secret manager; never committed).
- **Rate limit:** `{{SMS_RATE_LIMIT}}` (e.g. 10 req/sec per key).

```bash
SMS_KEY=$(printenv {{SMS_API_KEY_ENV}})
curl -s "{{SMS_API_BASE_URL}}/phone-numbers" -H "Authorization: $SMS_KEY"
```

## Common recipes

Set `SMS_KEY` and `PN` (phone-number id) first:

```bash
SMS_KEY=$(printenv {{SMS_API_KEY_ENV}})
PN={{SMS_PHONE_NUMBER_ID}}
```

### Find the most recent conversations (who texted, when)

```bash
curl -s "{{SMS_API_BASE_URL}}/conversations?phoneNumberId=$PN&maxResults=25" \
  -H "Authorization: $SMS_KEY" | python3 -m json.tool
```

Gotcha: conversations may carry **no names** — only `participants` (E.164 numbers) and a
last-activity timestamp. To map a number → person, read the thread (the owner often addresses
people by name, e.g. "Hi {{CONTACT_N_NAME}},..."), use the contacts endpoint, or check the
[SKILL.md](SKILL.md) contact map.

### Read a thread with a specific person

Array query params are a common trap. Example from one provider: `participants` had to be a
**repeated plain `participants=` key — `participants[]` returned 400** ("Expected array"). Also
URL-encode `+` as `%2B`, and pass `curl -g` so curl doesn't try to glob brackets in the value:

```bash
# messages with {{CONTACT_N_HANDLE}}, newest first
curl -gs "{{SMS_API_BASE_URL}}/messages?phoneNumberId=$PN&participants=%2B<E164_DIGITS>&maxResults=15" \
  -H "Authorization: $SMS_KEY" | python3 -c "
import sys,json
for m in json.load(sys.stdin).get('data',[]):
    print(m['createdAt'], m['direction'], repr(m.get('text'))[:200])
"
```

`direction` is incoming (from them) or outgoing (from us). Full body is the text field;
attachments are in `media` (see below).

### Send a reply

Recipients are usually an array (E.164). A send may return **202 Accepted** rather than 200.
**Sending is outward-facing to a real client — confirm the exact wording with the user before
sending.** (Unlike email, there is no harness deny-rule blocking SMS sends, so the guardrail here
is procedural: ask first.)

```bash
curl -s -X POST "{{SMS_API_BASE_URL}}/messages" \
  -H "Authorization: $SMS_KEY" -H "Content-Type: application/json" \
  -d '{"from":"{{BUSINESS_PHONE_NUMBER}}","to":["{{CONTACT_N_HANDLE}}"],"content":"Hi {{CONTACT_N_NAME}} — ..."}'
```

## Screenshots / attachments (`media`)

Verify empirically whether inbound MMS media is readable from the API — don't trust an old note
either way (one earlier note claimed media came back empty and was wrong). On one provider, both
list and get-by-id populated `media` as `[{"url": "{{SMS_MEDIA_URL_PATTERN}}", "type": "image/jpeg"}]`,
and the URL needed no auth header: fetch it, save to a file, and Read the file to see the image.

If the URL carries a signature, test whether it expires. Don't assume permanence for anything that
matters — copy it if it does.

```bash
curl -s -o "$TMPDIR/sms_media.jpg" "<url from the media array>"   # then Read the file
```

Record whether anything mirrors inbound messages into your database: {{SMS_INBOUND_MIRROR}}
(e.g. "nothing — read through the API above", or the webhook endpoint + table that stores them).
If a mirror was removed, note any leftover tables so nobody mistakes them for live data.

Full endpoint list (calls, contacts, tasks, webhooks): [quo-api-reference.md](quo-api-reference.md).
Recurring contacts and tone: [SKILL.md](SKILL.md) contact map, then [quo-conversations.md](quo-conversations.md).
