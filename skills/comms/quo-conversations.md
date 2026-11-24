# {{SMS_PROVIDER}} conversation log (template)

Captured SMS threads, kept as reference for **tone, who the recurring contacts are, and the kinds
of requests that come in** — so a future session knows what "address the latest message from
<person>" typically means and how {{TECH_OWNER_NAME}} tends to reply.

Privacy: trim to what teaches tone and request patterns. Strip end-user personal data (patient /
customer names, IDs, health or financial details) before saving; keep real logs out of shared or
template repos.

Format: `Us` = outgoing (from the `{{BUSINESS_PHONE_NUMBER}}` line, i.e. {{TECH_OWNER_NAME}}),
`<Name>` = the other participant. Times are UTC.

---

## {{CONTACT_N_NAME}} — {{CONTACT_N_ROLE}} · `{{CONTACT_N_HANDLE}}`

**Who they are:** {{CONTACT_N_ROLE}}; what they usually text about.
**Tone:** e.g. warm / formal / terse; how they sign off.
**How the owner replies:** e.g. plainly, owns platform issues, explains how the system works.

### Example thread — "<short topic>" (YYYY-MM-DD)

```
YYYY-MM-DD HH:MM  <Name>  <message, trimmed>
YYYY-MM-DD HH:MM  Us      <reply, trimmed>
```

**Takeaway:** one line on what this thread teaches (request type, tone, what "done" looked like).

---

## Illustrative example (fictional)

### Example thread — "can't see the join button" (2000-01-01)

```
2000-01-01 14:02  Alex  Hi! A couple of users say they can't find the join button today. Anything change?
2000-01-01 14:20  Us    Hi Alex — thanks for flagging. The button only appears once the host has opened the session; I'll make that clearer on the page.
2000-01-01 14:21  Alex  Perfect, thank you so much!
```

**Takeaway:** coordinator reports user-facing confusion; reply explains actual system behavior and
commits to a fix without over-promising a date.
