# {{EMAIL_PROVIDER}} conversation log (template)

Captured email threads from {{TECH_OWNER_NAME}}'s inbox (`{{TECH_OWNER_EMAIL}}`, plus any aliases
that land there), kept as reference for **who the recurring contacts are, the tone to match, and
the kinds of requests that come in** — so a future session knows what "address the latest email
from <person>" means and how {{TECH_OWNER_NAME}} tends to reply.

Privacy: trim bodies to what teaches tone and request patterns. Strip end-user personal data
before saving; keep real logs out of shared or template repos.

Format: `Us` = {{TECH_OWNER_NAME}} (outgoing), other name = the contact. Times are UTC; bodies
trimmed.

**Contact map:** see [SKILL.md](SKILL.md) — keep it in one place rather than duplicating here.

---

## {{CONTACT_N_NAME}} — `{{CONTACT_N_HANDLE}}` · {{CONTACT_N_ROLE}}

**Tone:** e.g. formal, brief, fixed sign-off. **Typical requests:** e.g. bug reports, approvals.

### Example thread — <short topic> (YYYY-MM-DD, "<subject line>")

```
From: <Name>   YYYY-MM-DD HH:MM
<body, trimmed>

From: Us       YYYY-MM-DD HH:MM
<reply, trimmed>
```

**Takeaway:** one line on what this thread teaches.

---

## Illustrative example (fictional)

### Example thread — bug report, shipped-fix reply (2000-01-01, "Error on the portal")

```
From: Jordan   2000-01-01 09:15
Hello, one of our locations is seeing an error message when they open the portal. Can you take a look?
Regards, Jordan

From: Us       2000-01-01 16:40
Hi Jordan, that's fixed and live now — it was a stale setting on that location's account. Let me know if it shows up again.
```

**Takeaway:** owner-level contact, formal and brief; reply leads with "fixed and live", gives a
one-line cause, no jargon.
