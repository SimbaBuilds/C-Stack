# {{PUSH_PROVIDER}} (push to {{TECH_OWNER_NAME}}'s phone)

`{{PUSH_BOT_NAME}}` via the {{PUSH_PROVIDER}} bot HTTP API. This is the channel for
notifying/alerting {{TECH_OWNER_NAME}} — not a client-facing channel, so it needs no send
confirmation.

```bash
TOKEN=$(printenv {{PUSH_BOT_TOKEN_ENV}})
CHAT_ID={{PUSH_CHAT_ID}}
# (or read bot_token / default_chat_id from a git-ignored comms/telegram-config.json)

# Text
curl -s -X POST "{{PUSH_API_BASE_URL}}/bot${TOKEN}/sendMessage" \
  -d "chat_id=${CHAT_ID}" --data-urlencode "text=Hello from Claude"

# Photo (inline, compressed) / document (original quality, any type)
curl -s -X POST "{{PUSH_API_BASE_URL}}/bot${TOKEN}/sendPhoto" \
  -F "chat_id=${CHAT_ID}" -F "photo=@/path/to/image.png" -F "caption=Screenshot"
curl -s -X POST "{{PUSH_API_BASE_URL}}/bot${TOKEN}/sendDocument" \
  -F "chat_id=${CHAT_ID}" -F "document=@/path/to/file.pdf"
```

Common optional flags (example from one bot API): a parse mode (Markdown variants need special
characters escaped, or use HTML), a silent-push flag, and a reply-to id for threading.

## Notes

- Sanity check: the bot API's "who am I" call (e.g. `getMe`) → ok + username `{{PUSH_BOT_NAME}}`.
- New recipient: they usually must message/start the bot first; then read their chat id from the
  bot's updates endpoint.
- Rate limits: `{{PUSH_RATE_LIMIT}}` (e.g. ~30 msg/sec globally, ~1 msg/sec per chat) — add sleeps
  for bulk sends.
- Bot link: `{{PUSH_BOT_URL}}`. The bot token grants full bot control — keep it in
  `{{PUSH_BOT_TOKEN_ENV}}` / a secret manager, never in the repo.
